const axios = require('axios');
const FormData = require('form-data');
const fs = require('fs');
const path = require('path');

async function run() {
  const wavPath = path.join(__dirname, '..', 'ai-service', 'test.wav');
  const form = new FormData();
  form.append('audio', fs.createReadStream(wavPath), {
    filename: 'test.wav',
    contentType: 'audio/wav',
  });

  try {
    const res = await axios.post('http://localhost:3000/api/search', form, {
      headers: form.getHeaders(),
    });
    console.log("Status:", res.status);
    console.log("Data:", res.data);
  } catch (err) {
    if (err.response) {
      console.error("Status:", err.response.status);
      console.error("Data:", err.response.data);
    } else {
      console.error(err.message);
    }
  }
}

run();
