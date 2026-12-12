// The cohort and mapping are frozen. Review these examples alongside any new solve.
export function explanation(subject, semester, result) {
  const count = result.other.n;
  switch (subject) {
    case 'econ':
      return [
        'Taking Research Methods & Statistics in semester 2 lets you take Public Economics in semester 4.',
        'Research Methods & Statistics now comes in semester 4. That’s too late for Public Economics, but four other economics courses follow.',
        count === 3 ? 'Three psychology courses in semester 5 leave one place for Behavioral Economics. Two more economics courses fit in spring.'
          : 'Research Methods & Statistics in semester 4 opens four economics courses. Banking needs a separate business course in semester 5.',
        'Research Methods & Statistics next runs in semester 6, too late to build on it. You can still study the economics of AI and banking.',
        'The spring options require Research Methods & Statistics or Entrepreneurship & Business Foundations. You’ve taken neither.'
      ][semester - 1];
    case 'film':
      if (semester < 3) return 'You can start with film and media in semester 3, then study adaptations, race and documentary making in your final year.';
      if (semester === 5) return 'You can make a documentary and study media in two other courses. Film & Text and Media & Race are both fall courses.';
      if (semester === 3) {
        if (count === 4) return 'Three psychology courses in semester 5 leave one place for Film & Text. You can still make a documentary in spring.';
        if (count === 6) return 'Keeping Medical & Health Psychology in semester 5 leaves room for three of the four fall courses in film and media.';
        return 'Two media courses in semester 4 prepare you for four more in the fall. The Documentary completes the sequence in spring.';
      }
      if (count === 7) return 'All four places in semester 5 go to film and media, mixing introductory and advanced work. One psychology course fits in spring.';
      if (count === 6) return 'Keeping Medical & Health Psychology in semester 5 leaves three places for film and media that fall and three more in spring.';
      return 'Two psychology courses stay in semester 5, leaving two places for film and media in the fall and three more in spring.';
    case 'ai':
      if (semester === 5) return 'AI Ethics and computer vision fit without prerequisites. Computer vision uses Python. Advanced AI needs earlier maths or programming.';
      if (semester === 4) return 'Programming in semester 5 opens two advanced AI courses. Deep learning needs Mathematical Methods, next planned for the final semester.';
      if (semester === 3) return count === 4 ? 'Programming comes too late for Decision-making in AI. Three AI courses fit alongside leadership psychology in the final semester.'
        : 'Programming in semester 5 lets you take reinforcement learning in spring. It comes too late for Decision-making in AI, a fall course.';
      return count === 6 ? 'Research Methods & Statistics leads to two psychology courses. Deep learning would need Mathematical Methods in semester 4.'
        : 'Programming and maths open three advanced AI courses. All four final places go to AI, so psychotherapy moves to semester 4.';
    case 'neuro':
      if (semester === 1) return 'Psycholinguistics is planned only in semester 2. Taking it now lets you study the brain mechanisms behind language.';
      if (semester === 5) return 'You’ve already studied neurobiology and perception. The last chance to add Higher Order Functions was semester 5.';
      return 'Higher Order Functions takes you from perception to memory and attention. Psycholinguistics was only an option in semester 2.';
    case 'soc':
      if (semester === 5) return 'Social Movements & Environmental Justice fits in spring. The three other sociology courses are planned only in fall.';
      if (semester < 3) return 'Introduction to Sociology in semester 3 prepares you for social theory in semester 5. All four sociology courses fit.';
      if (count === 4) return 'Three sociology courses run only in fall. Taking all three together in semester 5 leaves one place for psychology that term.';
      if (count === 2) return 'Three psychology courses in semester 5 leave one place for social theory. You can study social movements in spring.';
      return 'Without earlier Research Methods & Statistics, leadership psychology is out of reach. That frees a place for sociology in semester 5.';
    case 'env':
      if (semester === 5) return 'Just four places remain. Conservation biology, ecosystems and sustainable farming fit' +
        (count === 4 ? ' alongside natural hazards.' : ' alongside clinical psychology.');
      if (semester === 4) return 'Biodiversity and marine biology fit together in semester 5. You can then study ecosystems and sustainable farming in spring.';
      if (semester === 3) {
        if (count === 5) return 'Studying ecosystems in semester 4 prepares you for marine biology in semester 5. Psychology keeps three places that fall.';
        if (count === 8) return 'Two psychology courses in semester 5 leave room for marine biology and Sustainability Essentials I. Earth System Science Tools follows.';
        return 'Building with Nature replaces Youth Resilience to Extremism in semester 5. This leaves one psychology course that fall.';
      }
      if (count >= 14) return 'Year 2 is devoted to environmental science and its methods. Both Sustainability Essentials courses prepare you for resource recovery.';
      if (semester === 1 && count === 10) return 'Both Sustainability Essentials courses lead to recycling and geology. Each subject has five advanced courses.';
      if (semester === 1) return 'Nine psychology courses still leave room for 11 in environmental science. You study biodiversity before marine biology.';
      return 'Sustainability Essentials I opens Environmental Biogeochemistry. You can also study biodiversity before marine biology.';
  }
}

export function verdict(result, subjectName, pref) {
  if (!result.other.n && pref !== 'psych') return 'No economics course fits';
  if (result.met) {
    if (pref === 'equal') return 'Equal weight achieved';
    if (pref === 'psych') return 'Psychology leads';
    return subjectName + (subjectName === 'Film and media' ? ' take the lead' : ' takes the lead');
  }
  if (result.psych.n === result.other.n) return 'Equal counts and depth';
  return result.psych.n > result.other.n ? 'Psychology still leads' : subjectName + ' leads';
}
