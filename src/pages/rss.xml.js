import rss from '@astrojs/rss';
import { getCollection } from 'astro:content';

export async function GET(context) {
  // Traemos solo las ofertas activas
  const ofertas = await getCollection('ofertas', ({ data }) => data.activa === true);

  // Ordenadas de la más reciente a la más antigua
  const ofertasOrdenadas = ofertas.sort(
    (a, b) => b.data.fecha.getTime() - a.data.fecha.getTime()
  );

  return rss({
    title: 'djmarket | Ofertas de Equipos DJ, Hi-Fi y Formatos Físicos',
    description: 'Curaduría de oportunidades en audio profesional, alta fidelidad hogareña y vinilos en Argentina y Latam.',
    site: context.site,
    items: ofertasOrdenadas.map((item) => {
      const slug = item.data.slug || item.id;
      const data = item.data;

      return {
        title: `${data.titulo} - [${data.tienda}]`,
        pubDate: data.fecha,
        description: `Precio: ${data.moneda} $${data.precioActual.toLocaleString('es-AR')}. ${data.cuotas ? `Financiación: ${data.cuotas}.` : ''} Categoría: ${data.categoria}.`,
        link: `/ofertas/${slug}/`,
      };
    }),
    customData: `<language>es-AR</language>`,
  });
}