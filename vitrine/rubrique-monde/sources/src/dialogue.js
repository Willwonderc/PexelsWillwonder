// Injecte le voile et le dialogue de la rubrique à la fin de <body>, s'ils n'y sont pas déjà.
// Ce module est importé en premier : il s'exécute avant la coquille.
// Le bouton « Retour à l'ensemble des photos » : deux propositions. Choix par data-retour="manchette" ou "planche" sur #entree.
function boutonRetour(v) {
  const nom = 'Retour à l’ensemble des photos';
  if (v === 'manchette') return '<button type="button" id="fermer" class="sortie sortie--manchette" aria-label="' + nom + '">' +
    '<svg class="sortie-fleche" viewBox="0 0 36 12" aria-hidden="true" focusable="false"><path class="tige" pathLength="1" d="M2 6h33"/><path d="M7 1 2 6l5 5"/></svg>' +
    '<span class="sortie-texte"><span class="sortie-sur">Retour</span> <span class="sortie-nom">à l’ensemble des photos</span></span></button>';
  const photos = (window.MONDE && window.MONDE.photos) || [];
  const FL = [[-12,0],[-8.5,0],[-5,0],[-1.5,0],[2,0],[5.5,0],[9,0],[12.5,0],[-8,-4],[-4,-8],[0,-12],[-8,4],[-4,8],[0,12]];
  const points = Array.from({ length: 14 }, (_, i) => '<i style="--i:' + i + ';--x:' + (i % 5) + ';--y:' + ((i / 5) | 0) + ';--ax:' + FL[i][0] + 'px;--ay:' + FL[i][1] + 'px' +
    (photos[i] && photos[i].palette ? ';--k:' + photos[i].palette[0].c : '') + '"></i>').join('');
  return '<button type="button" id="fermer" class="sortie sortie--planche survol--' + SURVOL + '" aria-label="' + nom + '"><span class="planche" aria-hidden="true">' + points + '</span><span class="sortie-long">' + nom + '</span><span class="sortie-court">Galeries</span></button>';
}
const TON = (document.getElementById('entree') || { dataset: {} }).dataset.ton || '';
const SURVOL = (document.getElementById('entree') || { dataset: {} }).dataset.survol || 'fleche';
const variante = (document.getElementById('entree') || { dataset: {} }).dataset.retour || 'planche';
if (!document.getElementById('monde')) {
  document.body.insertAdjacentHTML('beforeend',
    '<div id="voile" hidden aria-hidden="true"></div>' +
    '<div id="monde"' + (TON ? ' data-ton="' + TON + '"' : '') + ' role="dialog" aria-modal="true" aria-label="Mes photos utilisées dans le monde" hidden>' +
    '<div id="decor" aria-hidden="true"></div>' +
    '<div class="barre"><a class="barre-titre" href="#monde">Les usages au travers du monde</a><div class="barre-actions">' +
    '<button type="button" id="passer" class="pilule pilule--douce" hidden>Passer l’ouverture</button>' +
    boutonRetour(variante) +
    '</div></div><main id="scene"></main><p id="annonce" class="vh" aria-live="polite"></p></div>');
}
// La bande de photographie du bouton sert aussi au voile d'ouverture : on reporte sa variable sur la racine.
{
  const b = document.getElementById('entree');
  const bande = b && getComputedStyle(b).getPropertyValue('--bande').trim();
  if (bande) document.documentElement.style.setProperty('--bande', bande);
}
