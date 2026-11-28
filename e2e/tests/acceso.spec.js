import { expect, test } from '@playwright/test';
import { AccesoPage } from '../pages/AccesoPage.js';

// Flujo crítico: acceso (login y recuperación de contraseña). Mueve el acceso a todo el sistema.
// Ojo con el límite de intentos del backend (5 fallos por IP+correo en 15 min): los tests de
// error usan un correo único cada vez, nunca el de la empresa semilla.
const unico = () => `${Date.now()}${Math.floor(Math.random() * 1000)}`;

test('la empresa inicia sesión y llega a su panel', async ({ page }) => {
  const acceso = new AccesoPage(page);
  await acceso.abrir();

  await acceso.llenar({ correo: 'contacto@constructora-andina.com', password: 'empresa123' });
  await acceso.ingresar.click();

  await expect(page).toHaveURL(/\/empresa\/trabajadores/);
  await expect(page.getByRole('heading', { name: 'Mis trabajadores' })).toBeVisible();
});

test('con credenciales incorrectas muestra el error y no guarda sesión', async ({ page }) => {
  const acceso = new AccesoPage(page);
  await acceso.abrir();

  await acceso.llenar({ correo: `nadie${unico()}@example.com`, password: 'clave-incorrecta-999' });
  await acceso.ingresar.click();

  await expect(page.getByRole('alert')).toHaveText('Correo o contraseña incorrectos');
  await expect(page).toHaveURL(/\/login/);
  expect(await page.evaluate(() => localStorage.getItem('titan_token'))).toBeNull();
});

test('recuperar contraseña confirma el envío sin revelar si el correo existe', async ({ page }) => {
  await page.goto('/olvide-password');

  await page.getByLabel('Correo electrónico').fill(`nadie${unico()}@example.com`);
  await page.getByRole('button', { name: 'Enviar enlace de recuperación' }).click();

  await expect(page.getByRole('heading', { name: 'Revisa tu correo' })).toBeVisible();
});

test('un enlace de restablecer contraseña inválido muestra el error', async ({ page }) => {
  await page.goto(`/crear-password?token=invalido-${unico()}`);

  await page.getByLabel('Nueva contraseña', { exact: true }).fill('Clave12345');
  await page.getByLabel('Confirmar contraseña').fill('Clave12345');
  await page.getByRole('button', { name: 'Guardar contraseña' }).click();

  await expect(page.getByRole('alert')).toHaveText('El enlace no es válido o ya expiró. Solicita uno nuevo.');
});
