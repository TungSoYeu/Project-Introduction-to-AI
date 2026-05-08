"""
DTW Matcher Module
Implements Dynamic Time Warping algorithm for melody matching.
Compares a query pitch contour against database entries to find best matches.
"""

import numpy as np
import librosa
from scipy.spatial.distance import cdist
from config import Config


def dtw_distance(query: np.ndarray, reference: np.ndarray) -> float:
    """
    Compute the Dynamic Time Warping distance between two pitch contours.

    DTW finds the optimal alignment between two time series that may vary
    in speed. This is essential because a person may hum faster or slower
    than the original melody.

    Algorithm (Dynamic Programming):
        1. Build cost matrix D[i][j] = |query[i] - reference[j]|
        2. Build accumulated cost matrix C[i][j] using recurrence:
           C[i][j] = D[i][j] + min(C[i-1][j], C[i][j-1], C[i-1][j-1])
        3. DTW distance = C[M-1][N-1] / (M + N)  (normalized)

    Time complexity: O(M × N)
    Space complexity: O(M × N), optimizable to O(N)

    Args:
        query: Normalized pitch contour from user's humming [q1, q2, ..., qM]
        reference: Normalized pitch contour from database [r1, r2, ..., rN]

    Returns:
        Normalized DTW distance (lower = more similar)
    """
    M = len(query)
    N = len(reference)

    # Initialize accumulated cost matrix with infinity
    C = np.full((M + 1, N + 1), np.inf)
    C[0, 0] = 0.0

    # Fill the accumulated cost matrix using dynamic programming
    for i in range(1, M + 1):
        for j in range(1, N + 1):
            # Local cost: absolute difference in pitch
            cost = abs(query[i - 1] - reference[j - 1])

            # Accumulated cost: current cost + minimum of three neighbors
            C[i, j] = cost + min(
                C[i - 1, j],        # Insertion (skip in reference)
                C[i, j - 1],        # Deletion (skip in query)
                C[i - 1, j - 1],    # Match (align both)
            )

    # Normalize by path length to make distance comparable
    # across sequences of different lengths
    normalized_distance = C[M, N] / (M + N)

    return float(normalized_distance)


def dtw_distance_windowed(
    query: np.ndarray,
    reference: np.ndarray,
    window_ratio: float = 0.2
) -> float:
    """
    Optimized DTW with Sakoe-Chiba band constraint.
    Only computes cells within a window around the diagonal,
    reducing complexity from O(M*N) to O(M*W) where W = window size.

    Args:
        query: Query pitch contour
        reference: Reference pitch contour
        window_ratio: Window size as ratio of sequence length (0.0 to 1.0)

    Returns:
        Normalized DTW distance
    """
    M = len(query)
    N = len(reference)
    window = max(int(max(M, N) * window_ratio), abs(M - N) + 1)

    C = np.full((M + 1, N + 1), np.inf)
    C[0, 0] = 0.0

    for i in range(1, M + 1):
        j_start = max(1, i - window)
        j_end = min(N + 1, i + window + 1)
        for j in range(j_start, j_end):
            cost = abs(query[i - 1] - reference[j - 1])
            C[i, j] = cost + min(
                C[i - 1, j],
                C[i, j - 1],
                C[i - 1, j - 1],
            )

    normalized_distance = C[M, N] / (M + N)
    return float(normalized_distance)


def dtw_distance_chroma(
    query_chroma: np.ndarray,
    ref_chroma: np.ndarray,
) -> float:
    """
    Compute Subsequence DTW distance between two chromagrams with
    key invariance via circular shifting.

    Subsequence DTW allows the shorter reference pattern to match
    against any sub-segment of a longer query (e.g. a 3-minute song).
    Key invariance is achieved by testing all 12 possible transpositions
    and picking the one with the lowest distance.

    Algorithm:
        1. For each of the 12 circular shifts (transpositions):
           a. Compute pairwise cosine distance matrix between frames
           b. Run Subsequence DTW (open-begin, open-end alignment)
           c. Track minimum distance
        2. Return the best (lowest) normalized distance

    Args:
        query_chroma: 12 × T_query chromagram from uploaded audio
        ref_chroma: 12 × T_ref chromagram from database

    Returns:
        Normalized Subsequence DTW distance (lower = more similar)
    """
    best_distance = np.inf

    for shift in range(12):
        # Circular shift: transpose the reference by `shift` semitones
        shifted_ref = np.roll(ref_chroma, shift=shift, axis=0)

        # Pairwise cosine distance between frames
        cost_matrix = cdist(query_chroma.T, shifted_ref.T, metric="cosine")

        # Subsequence DTW using librosa
        # C shape: (T_ref, T_query) — reference is fully aligned,
        # query is partially matched (finds best sub-segment)
        D, wp = librosa.sequence.dtw(
            C=cost_matrix.T,
            subseq=True,
            backtrack=True,
        )

        # In subseq=True, the path always ends at the last row of D (N-1)
        # The minimum accumulated cost across all possible endpoints is simply the min of the last row.
        # This completely avoids indexing issues with wp which changes shape depending on N vs M.
        total_cost = np.min(D[-1, :])
        
        # Normalize by reference length for stable cross-song comparison
        norm_dist = total_cost / ref_chroma.shape[1]

        best_distance = min(best_distance, norm_dist)

    return float(best_distance)


def find_matches(
    query_contour: np.ndarray,
    database: dict,
    top_n: int = None,
    use_windowed: bool = True,
    algorithm: str = "pitch",
) -> list[dict]:
    """
    Compare query against all entries in the database.
    Returns top-N matches sorted by DTW distance (ascending).

    Supports two algorithms:
        - "pitch" (default): 1D pitch contour DTW – optimized for humming/recording
        - "chroma": 2D chromagram Subsequence DTW – optimized for polyphonic uploads

    Args:
        query_contour: Normalized pitch contour (1D) or chromagram (12×N)
        database: Dict of {song_id: {"name": str, "contour": np.ndarray, ...}}
        top_n: Number of top results to return (default from config)
        use_windowed: Whether to use windowed DTW for pitch algorithm
        algorithm: "pitch" or "chroma"

    Returns:
        List of dicts with keys: song_id, song_name, distance, confidence
    """
    if top_n is None:
        top_n = Config.TOP_N_RESULTS

    results = []

    for song_id, song_data in database.items():
        if algorithm == "chroma":
            # Use Chroma Subsequence DTW for polyphonic audio
            ref_chroma = song_data.get("chroma_contour")
            if ref_chroma is None:
                continue
            ref_chroma = np.array(ref_chroma, dtype=float)
            if ref_chroma.ndim != 2 or ref_chroma.shape[0] != 12:
                continue

            distance = dtw_distance_chroma(query_contour, ref_chroma)
        else:
            # Use standard 1D pitch DTW for humming/recording
            reference_contour = song_data.get("contour")
            if reference_contour is None or len(reference_contour) < 5:
                continue

            dtw_func = dtw_distance_windowed if use_windowed else dtw_distance
            distance = dtw_func(query_contour, reference_contour)

        results.append({
            "song_id": song_id,
            "song_name": song_data.get("name", f"Song {song_id}"),
            "artist": song_data.get("artist", "Unknown"),
            "distance": round(distance, 4),
        })

    # Sort by distance (ascending - lower is better)
    results.sort(key=lambda x: x["distance"])

    # Calculate confidence scores for top results
    if results:
        best_dist = results[0]["distance"]
        worst_dist = results[-1]["distance"] if len(results) > 1 else best_dist + 1.0
        dist_range = worst_dist - best_dist if worst_dist > best_dist else 1.0

        for i, r in enumerate(results):
            # Base confidence from exponential decay of absolute distance
            if algorithm == "chroma":
                # Chroma distances (cosine-based) typically range 0.2–1.0
                base = np.exp(-r["distance"] * 2.0) * 100
            else:
                # Pitch distances typically range 0.5–5.0
                base = np.exp(-r["distance"] * 2.0) * 100

            # Relative confidence: how much better than the worst result
            relative = (1.0 - (r["distance"] - best_dist) / dist_range) * 100

            # Blend: 60% absolute + 40% relative ranking
            confidence = 0.6 * base + 0.4 * relative
            r["confidence"] = round(min(max(confidence, 0.1), 99.9), 1)

    return results[:top_n]
