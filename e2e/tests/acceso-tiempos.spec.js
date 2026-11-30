import { expect, test } from '@playwright/test';
import { AccesoPage } from '../pages/AccesoPage.js';
import { retrasarRespuestas } from './red-lenta.js';

// Parte 3 del reto (defectos de tiempos) sobre el flujo de acceso.
test('un doble clic en Ingresar envía un solo login', async ({ page }) => {
  await retrasarRespuestas(page, '**/api/auth/login', 'POST', 500);
  const logins = [];
  page.on('request', (request) => {
    if (request.method() === 'POST' && request.url().includes('/api/auth/login')) logins.push(request);
  });
  const acceso = new AccesoPage(page);
  await acceso.abrir();
  await acceso.llenar({ correo: 'contacto@constructora-andina.com', password: 'empresa123' });

  await acceso.ingresar.dblclick();

  await expect(page).toHaveURL(/\/empresa\/trabajadores/);
  expect(logins).toHaveLength(1);
});

test.describe('con la sesión ya iniciada', () => {
  test.use({ storageState: '.auth/empresa.json' });

  test('si /me tarda en responder no te manda al login', async ({ page }) => {
    await retrasarRespuestas(page, '**/api/auth/me', 'GET', 1500);

    await page.goto('/empresa/trabajadores');

    await expect(page.getByRole('heading', { name: 'Mis trabajadores' })).toBeVisible();
    await expect(page).toHaveURL(/\/empresa\/trabajadores/);
  });
});
