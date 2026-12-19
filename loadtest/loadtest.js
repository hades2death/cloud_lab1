import http from 'k6/http';
import { check, sleep } from 'k6';

const BASE_URL = __ENV.BASE_URL || 'http://localhost:8000';

export const options = {
  stages: [
    { duration: '2m', target: Number(__ENV.VUS || 30) }, // наростання до N
    { duration: '5m', target: Number(__ENV.VUS || 30) }, // стале навантаження
    { duration: '2m', target: 0 },                       // спад до 0
  ],
};

export default function () {
  // 1 операція запису
  const createRes = http.post(
    `${BASE_URL}/items`,
    JSON.stringify({ title: `loadtest-${__VU}-${__ITER}` }),
    { headers: { 'Content-Type': 'application/json' } }
  );
  check(createRes, { 'POST /items 201': (r) => r.status === 201 });

  let createdId = null;
  if (createRes.status === 201) {
    createdId = createRes.json('id');
  }

  // 9 операцій читання (список постів, окремий пост включно зі щойно створеним, health)
  for (let i = 0; i < 4; i++) {
    const listRes = http.get(`${BASE_URL}/items`);
    check(listRes, { 'GET /items 200': (r) => r.status === 200 });
  }
  if (createdId) {
    for (let i = 0; i < 4; i++) {
      const itemRes = http.get(`${BASE_URL}/items/${createdId}`);
      check(itemRes, { 'GET /items/{id} 200': (r) => r.status === 200 });
    }
  }
  const healthRes = http.get(`${BASE_URL}/health`);
  check(healthRes, { 'GET /health 200': (r) => r.status === 200 });

  sleep(0.5);
}