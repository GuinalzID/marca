// Exporta cada tamanho a partir do original, preservando a transparência.
import sharp from 'sharp';
import { readFileSync } from 'node:fs';

const input = readFileSync(0);
if (process.argv.includes('--metadata')) {
  const {format, width, height, pages} = await sharp(input).metadata();
  console.log(JSON.stringify({format, width, height, pages}));
} else {
  await exportSizes(JSON.parse(input));
}

async function exportSizes(jobs) {
  const result = {};
  for (const { stem, source, widths, originals } of jobs) {
    const buffer = Buffer.from(source, 'base64');
    for (const width of widths) {
      const existing = originals[width];
      const png = existing ? Buffer.from(existing.data, 'base64') :
        await sharp(buffer, stem === 'favicon' ? { density: 288 } : {})
          .resize({width}).png().toBuffer();
      const {height, width: actual} = await sharp(png).metadata();
      if (actual !== width) throw Error(stem);
      const id = existing ? existing.id : stem + '@' + width + '.png';
      if (!existing) result[id] = [width, height, png.toString('base64')];
      const webp = await sharp(png).webp({lossless:true, effort:3}).toBuffer();
      result[stem + '@' + width + '.webp'] = [width, height, webp.toString('base64')];
    }
  }
  process.stdout.write(JSON.stringify(result));
}
