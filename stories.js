// ストーリー定義と実データとの照合。DOM と three.js に依存しない。
export { findEdgesBetween, validateStories } from './engine/stories_lib.js';

export const STORIES = [
  {
    id: 'S1',
    title: '問いの誕生',
    title_en: 'The birth of the question',
    nodeIds: ['THALES', 'SOCRATES', 'PLATO', 'ARISTOTLE'],
    edgeTypes: ['影響', '師弟', '師弟'],
    text: [
      'タレスが万物の根源を問い始めたとき、哲学は神話から分かれた。',
      'ソクラテスはその問いを自然から人間へ向け直し、プラトンは弟子として受け継いだ。',
      'アリストテレスはプラトンの弟子となり、その体系を受けて学問全体を組み直した。',
    ],
    text_en: [
      'When Thales began asking after the origin of all things, philosophy parted from myth.',
      'Socrates turned that question from nature toward human beings, and Plato inherited it as his pupil.',
      'Aristotle became Plato\'s pupil and, receiving that system, rebuilt the whole of learning.',
    ],
    focus: [[0], [1], [2]],
  },
  {
    id: 'S2',
    title: '神と理性の千年',
    title_en: 'A thousand years of God and reason',
    nodeIds: ['AUGUSTINE', 'AQUINAS', 'SCHOLASTICISM', 'DESCARTES'],
    edgeTypes: ['影響', '帰属', '批判'],
    text: [
      'アウグスティヌスの思索は、中世の神学者たちへの長い影響の源になった。',
      'アクィナスはその流れのただ中でスコラ学を完成させた。',
      '千年を経て、デカルトはスコラ学の方法そのものを批判し、哲学を明証から再び始めた。',
    ],
    text_en: [
      'Augustine\'s thought became the source of a long influence on the theologians of the Middle Ages.',
      'Aquinas, standing in that current, brought Scholasticism to completion.',
      'A thousand years on, Descartes criticized the scholastic method itself and began philosophy again from evidence.',
    ],
    focus: [[0], [1], [2]],
  },
  {
    id: 'S3',
    title: '経験か、理性か',
    title_en: 'Experience or reason?',
    nodeIds: ['LOCKE', 'HUME', 'KANT'],
    edgeTypes: ['影響', '影響'],
    text: [
      'ロックは心を白紙とみなし、知識の源泉を経験に置いた。',
      'ヒュームはその経験論を懐疑へ推し進め、因果の必然を揺るがした。',
      'カントはヒュームに目覚めさせられたと記し、経験と理性の双方を裁く批判哲学へ進んだ。',
    ],
    text_en: [
      'Locke took the mind to be a blank slate and placed the source of knowledge in experience.',
      'Hume pushed that empiricism toward skepticism and shook the necessity of causality.',
      'Kant recorded that Hume had awoken him, and advanced to a critical philosophy that judges both experience and reason.',
    ],
    focus: [[0, 1], [2]],
  },
];
