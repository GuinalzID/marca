// Executar na raiz do consumidor. As entradas vêm de um commit do clone de marca.
import { execFileSync } from 'node:child_process';
import { existsSync, lstatSync, mkdirSync, readFileSync, realpathSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const fonte = realpathSync(dirname(fileURLToPath(import.meta.url)));
const destino = realpathSync('.');
const git = (cwd, ...args) => execFileSync('git', args, { cwd, encoding: 'utf8' });
function projeto(cwd) {
  if (realpathSync(git(cwd, 'rev-parse', '--show-toplevel').trim()) !== cwd)
    throw Error('Execute na raiz do projeto');
  const url = git(cwd, 'remote', 'get-url', 'origin').trim();
  const repo = /^(?:https:\/\/github\.com\/|git@github\.com:)GuinalzID\/([\w-]+)(?:\.git)?$/i.exec(url);
  if (!repo) throw Error('Origin fora de GuinalzID');
  return repo[1];
}
const repo = projeto(destino);
if (projeto(fonte) !== 'marca' ||
    !['id', 'conta', 'assinaturas', 'ServiceProvider', 'RCF-transversal', 'mirroring-from-free-to-paid'].includes(repo))
  throw Error('Confira os projetos de origem e destino');
const adotar = process.argv[2] === '--adotar';
if (process.argv.length !== (adotar ? 3 : 2)) throw Error('Use apenas --adotar ou nenhum argumento');
const lock = 'marca.json';
const commit = adotar ? git(fonte, 'rev-parse', 'HEAD').trim() : JSON.parse(readFileSync(lock)).commit;
if (!/^[0-9a-f]{40}$/.test(commit)) throw Error('Commit de marca inválido');
const pasta = repo === 'assinaturas' ? 'src/site/public/guinalz' : repo === 'id' ? 'public/guinalz' : 'guinalz';
const arquivos = new Map();
const itens = ['simbolo-cor', 'guinalzid-cor', 'guinalzid-inversa'];
if (repo === 'assinaturas') itens.push('guinalz-cor', 'guinalz-inversa');
function ler(nome) {
  return git(fonte, 'show', commit + ':oficial/svg/' + nome + '.svg');
}
for (const nome of itens) arquivos.set(pasta + '/' + nome + '.svg', ler(nome));
// Revisões anteriores à oficialização continuam verificáveis sem acrescentar arquivos.
const compasso = ['id', 'assinaturas'].includes(repo) &&
  git(fonte, 'ls-tree', '--name-only', commit, 'oficial/compasso').trim() !== '';
if (compasso) {
  const base = repo === 'assinaturas' ? 'src/site/public' : 'public';
  const recurso = nome => git(fonte, 'show', commit + ':oficial/compasso/' + nome);
  for (const nome of ['compasso-cor', 'compasso-inversa', 'simbolo-cor', 'simbolo-inversa']) {
    arquivos.set(base + '/compasso/' + nome + '.svg', recurso('svg/' + nome + '.svg'));
  }
  if (repo === 'assinaturas') {
    arquivos.set(base + '/marca.svg', recurso('web/favicon.svg'));
    arquivos.set('src/ui/paleta.css', recurso('web/paleta.css').replaceAll('\r\n', '\n'));
  }
}
if (repo === 'id') arquivos.set('public/guinalz/favicon.svg', git(fonte, 'show', commit + ':oficial/web/guinalzid/favicon.svg'));
const aviso = '// Gerado de GuinalzID/marca · veja marca.json\n';
if (repo === 'conta') {
  const arte = ler('guinalzid-cor').replace(/width="[^"]+" height="[^"]+"/, 'width="168" height="36"');
  arquivos.set('src/marca.mjs', aviso + 'export const assinatura = ' + JSON.stringify(arte) + ';\n');
}
if (repo === 'ServiceProvider') {
  const arte = ler('simbolo-cor');
  const partes = Array.from(arte.matchAll(/<path fill="([^"]+)" d="([^"]+)"\/>/g), m => [m[1], m[2]]);
  if (!partes.length || partes.length !== (arte.match(/<path/g) || []).length)
    throw Error('Formato de símbolo incompatível');
  const simbolo = { viewBox: arte.match(/viewBox="([^"]+)"/)[1], partes };
  arquivos.set('src/marca.mjs', aviso + 'export const simbolo = ' + JSON.stringify(simbolo, null, 2) + ';\n');
}
const manifesto = { origem: 'https://github.com/GuinalzID/marca', commit, pasta: 'oficial/svg', arquivos: [...arquivos.keys()] };
arquivos.set(lock, JSON.stringify(manifesto, null, 2) + '\n');
const pendentes = [];
for (const [rel, dados] of arquivos) {
  let local = destino;
  for (const segmento of rel.split('/')) {
    local = join(local, segmento);
    const st = lstatSync(local, { throwIfNoEntry: false });
    if (st && (st.isSymbolicLink() || (st.isFile() && st.nlink > 1) || realpathSync(local) !== local))
      throw Error('Caminho indireto em ' + rel);
  }
  if (!existsSync(local) || readFileSync(local, 'utf8').replaceAll('\r\n', '\n') !== dados)
    pendentes.push([local, dados, rel]);
}
if (!adotar && pendentes.length) throw Error('Divergência em ' + pendentes.map(p => p[2]).join(', '));
for (const [local, dados] of pendentes) {
  mkdirSync(dirname(local), { recursive: true });
  writeFileSync(local, dados);
}
console.log(repo, commit, pendentes.length, 'atualizações');
