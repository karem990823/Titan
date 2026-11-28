// Simula una red lenta: la petición llega al servidor de inmediato,
// pero su respuesta se entrega al navegador "ms" milisegundos después.
export async function retrasarRespuestas(page, patron, metodo, ms) {
  await page.route(patron, async (route) => {
    if (route.request().method() !== metodo) return route.continue();
    const response = await route.fetch();
    await new Promise((resolver) => setTimeout(resolver, ms));
    await route.fulfill({ response });
  });
}
