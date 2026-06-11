"""
Database Seeder for Speech-to-Text Lyrics Search
Seeds PostgreSQL with sample songs and their lyrics.
"""

import os
import psycopg2

# ─── Well-Known Songs with Lyrics ───────────────────────────────────

SONGS = {
    "happy_birthday": {
        "name": "Happy Birthday",
        "artist": "Traditional",
        "lyrics": "Happy birthday to you, happy birthday to you, happy birthday dear friend, happy birthday to you.",
        "duration": 30.0,
    },
    "twinkle_twinkle": {
        "name": "Twinkle Twinkle Little Star",
        "artist": "Traditional",
        "lyrics": "Twinkle twinkle little star, how I wonder what you are. Up above the world so high, like a diamond in the sky. Twinkle twinkle little star, how I wonder what you are.",
        "duration": 45.0,
    },
    "jingle_bells": {
        "name": "Jingle Bells",
        "artist": "James Lord Pierpont",
        "lyrics": "Dashing through the snow, in a one horse open sleigh. O'er the fields we go, laughing all the way. Bells on bobtails ring, making spirits bright. What fun it is to ride and sing a sleighing song tonight. Jingle bells, jingle bells, jingle all the way.",
        "duration": 60.0,
    },
    "mary_had_a_little_lamb": {
        "name": "Mary Had A Little Lamb",
        "artist": "Traditional",
        "lyrics": "Mary had a little lamb, its fleece was white as snow. And everywhere that Mary went, the lamb was sure to go.",
        "duration": 30.0,
    },
    "chuc_mung_sinh_nhat": {
        "name": "Chúc Mừng Sinh Nhật",
        "artist": "Nhạc Thiếu Nhi",
        "lyrics": "Mừng ngày sinh một đóa hoa, mừng ngày sinh một khúc ca. Mừng ngày đã sinh cho đời, một bông hoa xinh rực rỡ. Cuộc đời em là đóa hoa, cuộc đời em là khúc ca. Cuộc đời sẽ thêm tươi đẹp, vì những bước chân của em.",
        "duration": 60.0,
    },
    "mot_con_vit": {
        "name": "Một Con Vịt",
        "artist": "Nhạc Thiếu Nhi",
        "lyrics": "Một con vịt xòe ra hai cái cánh. Nó kêu rằng quác quác quác quạc quạc quạc. Gặp hồ nước nó bì bà bì bõm. Lúc lên bờ vẫy cái cánh cho khô.",
        "duration": 45.0,
    },
    "chau_len_ba": {
        "name": "Cháu Lên Ba",
        "artist": "Nhạc Thiếu Nhi",
        "lyrics": "Cháu lên ba cháu đi mẫu giáo. Cô thương cháu vì cháu không khóc nhè. Không khóc nhè để mẹ trồng cây trái. Ba vào nhà máy ông bà vui cấy cày.",
        "duration": 45.0,
    },
    "tien_quan_ca": {
        "name": "Tiến Quân Ca",
        "artist": "Văn Cao",
        "lyrics": "Đoàn quân Việt Nam đi, chung lòng cứu quốc. Bước chân dồn vang trên đường gập ghềnh xa. Cờ in máu chiến thắng mang hồn nước. Súng ngoài xa chen khúc quân hành ca.",
        "duration": 60.0,
    },
    "hello": {
        "name": "Hello",
        "artist": "Adele",
        "lyrics": "Hello, it's me. I was wondering if after all these years you'd like to meet. To go over everything. They say that time's supposed to heal ya, but I ain't done much healing.",
        "duration": 295.0,
    },
    "shape_of_you": {
        "name": "Shape of You",
        "artist": "Ed Sheeran",
        "lyrics": "The club isn't the best place to find a lover so the bar is where I go. Me and my friends at the table doing shots drinking fast and then we talk slow.",
        "duration": 233.0,
    },
}


def seed_postgres(connection_string: str):
    """
    Seed the PostgreSQL database with lyrics data.
    """
    print(f"Connecting to DB: {connection_string}")
    conn = psycopg2.connect(connection_string)
    cursor = conn.cursor()

    # Read and execute schema
    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    with open(schema_path, "r", encoding="utf-8") as f:
        cursor.execute(f.read())

    # Clear existing data
    cursor.execute("DELETE FROM songs")

    # Insert songs
    for song_id, song_data in SONGS.items():
        cursor.execute(
            """
            INSERT INTO songs (name, artist, lyrics, duration_seconds)
            VALUES (%s, %s, %s, %s)
            """,
            (
                song_data["name"],
                song_data["artist"],
                song_data["lyrics"],
                song_data["duration"],
            ),
        )
        # Print safely
        try:
            print(f"Seeded: {song_data['name']}")
        except UnicodeEncodeError:
            print(f"Seeded: {song_id}")
    conn.commit()
    cursor.close()
    conn.close()
    print(f"\nDatabase seeded with {len(SONGS)} songs and lyrics!")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Lyrics Database Seeder")
    parser.add_argument(
        "--db",
        type=str,
        help="PostgreSQL connection string (e.g., postgresql://user:pass@host/db)",
        default="postgresql://postgres:postgres@localhost:5432/melodyfind"  # Adjust if needed
    )
    args = parser.parse_args()

    print("=== Seeding PostgreSQL database ===")
    seed_postgres(args.db)
