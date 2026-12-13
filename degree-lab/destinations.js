// Only subjects used by the seven public reference groups are needed here.
// Each row lists primary and secondary course links. See destinations.md.
const links = {
  LAWJ: ['GOSGATE102 GOSLAWJ111 GOSLAWJ211 GOSLAWJ212 GOSLAWJ213 GOSLAWJ311 GOSLAWJ312 BENBUSI311'],
  POLI: ['GOSPOLI111 GOSPOLI112 GOSPOLI212 GOSPOLI311 GOSPOLI312 GOSPOLI313', 'ENSDELT312'],
  SOCI: ['GOSSOCI111 GOSSOCI214 GOSSOCI215 GOSSOCI311', 'GOSGATE102 GOSSOCI212'],
  ECON: ['BENECON111 BENECON211 BENECON212 BENECON311 BENECON312 BENECON314 BENBUSI211 BENBUSI312', 'BENENTR312'],
  COMP: ['DISGATE101 DISCOMP211 DISCOMP212 DISCOMP213 DISCOMP311 DISCOMP312 DISARIN211 DISARIN311 DISARIN312 DISDATA212 DISDATA312', 'DISARIN212'],
  DATA: ['DISDATA111 DISDATA211 DISDATA311', 'DISDATA212 DISARIN312'],
  COGN: ['HCBGATE102 HCBCOGN112 HCBCOGN212 HCBCOGN311', 'HCBCOGN312'],
  LING: ['HCBCOGN312 MCCCOMM211'],
  LIFE: ['HCBGATE101 HCBLIFE211 HCBLIFE212 HCBLIFE213 HCBLIFE214 HCBLIFE311 ENSECOL111 ENSECOL211', 'HCBCOGN112 ENSECOL112 ENSECOL212 ENSECOL311'],
  BIOM: ['HCBBIOM111 HCBBIOM211 HCBBIOM311 HCBBIOM312 HCBBIOM313', 'HCBGATE101 HCBLIFE311'],
  EART: ['ENSENVI111 ENSENVI112 ENSENVI211 ENSENVI212 ENSENVI213 ENSENVI311 ENSENVI312', 'ENSDELT211 ENSSUST111 ENSSUST315'],
  ENVI: ['ENSGATE101 ENSGATE201 ENSDELT111 ENSDELT211 ENSDELT312 ENSSUST111 ENSSUST112 ENSSUST313 ENSSUST315', 'ENSECOL312 ENSSUST211 ENSSUST311 GOSSOCI215 MCCCOMM212'],
  FTME: ['MCCMEDI111 MCCMEDI112 MCCMEDI211 MCCMEDI212 MCCMEDI311 MCCMEDI312', 'MCCLITR311'],
  LITR: ['MCCLITR111 MCCLITR112 MCCLITR211 MCCLITR212 MCCLITR311 MCCLITR312 MCCCOMM312', 'MCCCOMM211'],
};

function subjectDepth(courses) {
  const support = {};
  for (const [subject, paths] of Object.entries(links)) {
    let score = 0, advanced = false;
    paths.forEach((codes, i) => {
      for (const c of codes.split(' ')) {
        if (!courses.has(c)) continue;
        const gateway = c.includes('GATE');
        score += (i ? 0.5 : 1) * (gateway ? 0.5 : 1);
        if (!i && !gateway && Number(c.at(-3)) >= 2) advanced = true;
      }
    });
    support[subject] = advanced ? score : 0;
  }
  return support;
}

// Evaluate each approved example against actual coursework. Nothing is selected
// from a field name, slider position, story title, user history or earlier plan.
export function destinations(plan) {
  const result = {heading: 'Master’s programmes', programmes: [], employers: []};
  if (!Array.isArray(plan) || plan.length !== 6 ||
      !plan.every(row => Array.isArray(row) && row.length === 4)) return result;
  const courses = new Set(plan.flat());
  if (courses.size !== 24 || !courses.has('ACCPPDE101') ||
      [...courses].some(c => typeof c !== 'string' || !/^[A-Z]{7}[123]\d\d$/.test(c))) return result;
  const depth = subjectDepth(courses);
  const related = (...subjects) =>
    subjects.every(s => depth[s] >= 1.5) && subjects.some(s => depth[s] >= 3);
  const has = (...codes) => codes.every(c => courses.has(c));
  const any = (...codes) => codes.some(c => courses.has(c));
  const programmes = new Map(), employers = new Set();
  function include(condition, pairs, names = []) {
    if (!condition) return;
    for (const pair of pairs) programmes.set(pair.join('\n'), pair);
    for (const name of names) employers.add(name);
  }

  if (related('LAWJ', 'POLI', 'SOCI')) {
    include(has('GOSPOLI112', 'GOSPOLI312'), [
      ['Political Science', 'University of Amsterdam'],
      ['Public Administration', 'Leiden University'],
    ], ['Dutch Ministry of the Interior and Kingdom Relations', 'Gemeente Den Haag', 'Province of Zeeland']);
    include(has('GOSPOLI212', 'GOSLAWJ212'), [
      ['Global Governance and Diplomacy', 'University of Oxford'],
      ['International Relations and Diplomacy', 'Leiden University'],
      ['Public International Law', 'Utrecht University'],
    ]);
    include(has('GOSPOLI311', 'GOSLAWJ312'), [], ['European Commission']);
    include(has('GOSLAWJ213') && any('GOSLAWJ211', 'GOSLAWJ311', 'GOSLAWJ312'), [
      ['Juris Doctor', 'Georgetown University'],
    ], ['De Rechtspraak']);
    include(has('GOSLAWJ211', 'GOSGATE102'), [
      ['Comparative Criminal Justice', 'Leiden University'],
      ['Criminology and Criminal Justice', 'University of Oxford'],
    ]);
    include(has('GOSPOLI313', 'GOSLAWJ111'), [['Conflict Studies and Human Rights', 'Utrecht University']]);
    include(has('GOSPHIL212', 'GOSPOLI312'), [
      ['Philosophy and Public Policy', 'London School of Economics and Political Science'],
    ]);
    include(has('GOSSOCI214', 'GOSSOCI311'), [['Sociology', 'London School of Economics and Political Science']]);
  }

  // Keep the entire sparse group together. Never partition it by other attributes.
  include(related('ECON', 'DATA') && has('DISDATA111', 'DISDATA211', 'BENECON111') &&
    any('BENECON211', 'BENECON212', 'BENECON311', 'BENECON312', 'BENECON314'), [
    ['Applied Data Science', 'Utrecht University'],
    ['Economics', 'Tinbergen Institute'],
  ]);

  const data = has('DISDATA211') && any('DISDATA311', 'DISDATA212', 'DISMATH314', 'BENECON312');
  // A single psycholinguistics bridge only qualifies alongside two deep strands.
  if (related('COGN', 'COMP') && (depth.LING >= 1.5 ||
      (has('HCBCOGN312') && depth.COGN >= 3 && depth.COMP >= 3))) {
    include(has('HCBCOGN312') && any('HCBCOGN311', 'HCBCOGN212'), [
      ['Cognitive Neuroscience: Language and Communication', 'Radboud University'],
      ['Evolution of Language and Cognition', 'University of Edinburgh'],
    ]);
    include(has('HCBCOGN312', 'MCCCOMM211'), [['Linguistics', 'Utrecht University']]);
    include(has('HCBCOGN112', 'HCBCOGN311'), [
      ['Behavioural and Cognitive Neurosciences', 'University of Groningen'],
      ['Neuroscience and Cognition', 'Utrecht University'],
    ], ['Berlin School of Mind and Brain']);
    include(has('HCBCOGN212', 'HCBCOGN311'), [['Cognitive Science', 'Comenius University in Bratislava']]);
    include(has('DISCOMP311', 'DISCOMP213'), [['Software Science', 'Radboud University']]);
    include(has('DISDATA211', 'DISDATA311'), [['Artificial Intelligence', 'Utrecht University']]);
    include(data, [['Applied Data Science', 'Utrecht University'], ['Data Science', 'University of Helsinki']],
      ['KLM', 'Xomnia']);
  }

  if (related('LIFE', 'BIOM')) {
    include(has('HCBLIFE211', 'HCBBIOM313'), [
      ['Biomedical Sciences', 'Leiden University'],
      ['Biomedicine', 'Karolinska Institutet'],
      ['Molecular Mechanisms of Disease', 'Radboud University'],
    ]);
    include(has('HCBLIFE211', 'HCBLIFE311'), [
      ['Genomic Medicine', 'Trinity College Dublin'],
      ['Molecular and Cellular Life Sciences', 'Utrecht University'],
    ]);
    include(has('HCBBIOM311') && any('HCBBIOM313', 'HCBLIFE213'), [
      ['Drug Innovation', 'Utrecht University'],
    ], ['Medicines Evaluation Board (CBG-MEB)']);
    include(has('HCBBIOM312') && any('HCBLIFE211', 'HCBLIFE214'), [
      ['Immunology', 'Imperial College London'],
      ['Infection and Immunity', 'Utrecht University'],
    ]);
    include(has('HCBBIOM211', 'HCBLIFE212'), [['Human Movement Sciences', 'Vrije Universiteit Amsterdam']]);
    include(has('HCBBIOM111', 'HCBPSYC211') && any('HCBPSYC313', 'DISMATH314'), [
      ['Epidemiology', 'Utrecht University'],
      ['Global Health Science and Epidemiology', 'University of Oxford'],
    ], ['Nivel']);
    include(has('HCBLIFE214', 'HCBLIFE311', 'HCBBIOM313'), [], ['Prinses Máxima Centrum']);
    include(has('HCBLIFE214', 'HCBLIFE211', 'HCBBIOM312'), [], ['Radboudumc']);
  }

  const water = has('ENSDELT211') && any('ENSENVI212', 'ENSENVI112', 'ENSSUST315');
  const governance = any('ENSDELT312', 'GOSPOLI312', 'ENSSUST315');
  const observation = has('ENSENVI211') && any('ENSENVI213', 'ENSSUST315', 'DISDATA211');
  if (related('EART', 'ENVI', 'ECON')) {
    include(water, [['Water Science and Management', 'Utrecht University']],
      ['Deltares', 'KWR Water Research Institute']);
    include(water && governance, [
      ['Water Science, Policy and Management', 'University of Oxford'],
    ], ['Ministry of Infrastructure and Water Management']);
    include(water && has('ENSDELT111') && governance, [
      ['Coastal Science and Policy', 'University of California, Santa Cruz'],
    ]);
    include(has('ENSSUST111') && any('ENSENVI112', 'ENSENVI211'), [
      ['Climate Change', 'University of Copenhagen'],
    ]);
    include(has('ENSENVI212') && any('ENSENVI311', 'ENSENVI312'), [
      ['Earth and Environment', 'Wageningen University & Research'],
      ['Environmental Sciences', 'Wageningen University & Research'],
    ]);
    include(has('ENSSUST211', 'ENSSUST311'), [['Energy Science', 'Utrecht University']], ['Rural Energy Foundation']);
    include(has('ENSDELT312') && any('BENECON311', 'GOSPOLI312', 'ENSSUST315'), [
      ['Environmental Policy', 'University College Dublin'],
      ['Sustainable Development', 'Utrecht University'],
    ], ['Stichting Natuur en Milieu']);
    include(observation, [['Geo-Information Science', 'Wageningen University & Research']]);
  }
  if (related('EART', 'COMP', 'DATA')) {
    include(data, [['Applied Data Science', 'Utrecht University'], ['Data Science', 'Utrecht University']],
      ['Accenture', 'Capgemini', 'Unilever']);
    include(has('DISDATA211', 'DISDATA311'), [
      ['Artificial Intelligence', 'Utrecht University'],
      ['Data Science and Artificial Intelligence', 'Eindhoven University of Technology'],
      ['Machine Learning', 'University College London'],
    ]);
    include(has('DISCOMP311') && any('DISCOMP312', 'DISCOMP213', 'DISCOMP211'), [
      ['Computing Science', 'Simon Fraser University'],
      ['Computing Science', 'Utrecht University'],
    ]);
    include(observation, [['Geo-Information Science', 'Wageningen University & Research']]);
    include(water, [['Water Science and Management', 'Utrecht University']], ['Deltares']);
    include(has('ENSSUST111', 'ENSENVI213'), [['Climate Studies', 'Wageningen University & Research']]);
  }

  // Film & Media and its predecessor Theatre and Media Studies share one strand.
  if (related('FTME', 'LITR')) {
    include(has('MCCMEDI111', 'MCCLITR311'), [['Film Studies', 'University of Edinburgh']]);
    include(has('MCCMEDI312', 'MCCMEDI111'), [['Film and Photographic Studies', 'Leiden University']], ['The Mill']);
    include(has('MCCLITR311') && any('MCCHEAM312', 'MCCHEAM316'), [['Art and Film Studies', 'University of Essex']]);
    include(has('MCCMEDI211', 'MCCMEDI112'), [['New Media and Digital Culture', 'Utrecht University']]);
    include(has('MCCLITR312', 'MCCLITR211'), [
      ['Comparative Literary Studies', 'Utrecht University'],
      ['Literary Studies', 'University of Groningen'],
    ]);
    include(has('MCCLITR312', 'MCCCOMM211'), [['Literary Linguistics', 'University of Nottingham']]);
    include(has('MCCLITR212', 'MCCCOMM312'), [], ['JoVE', 'Springer Nature']);
  }

  const compare = (a, b) => a.localeCompare(b, 'en');
  result.programmes = [...programmes.values()].sort(([a, x], [b, y]) => compare(a, b) || compare(x, y));
  result.employers = [...employers].sort(compare);
  if (result.programmes.some(([p]) => p === 'Juris Doctor')) result.heading = 'Postgraduate programmes';
  return result;
}
