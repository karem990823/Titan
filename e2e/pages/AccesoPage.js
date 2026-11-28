// Objeto de página del login. Solo locators y acciones repetidas: las aserciones se quedan en los tests.
export class AccesoPage {
  constructor(page) {
    this.page = page;
    this.correo = page.getByLabel('Correo Electrónico');
    // exact: el botón "Mostrar u ocultar contraseña" también contiene la palabra
    this.password = page.getByLabel('Contraseña', { exact: true });
    this.ingresar = page.getByRole('button', { name: 'Ingresar al sistema' });
  }

  async abrir() {
    await this.page.goto('/login');
  }

  async llenar({ correo, password }) {
    await this.correo.fill(correo);
    await this.password.fill(password);
  }
}
