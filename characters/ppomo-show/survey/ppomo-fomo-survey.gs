/**
 * Ppomo FOMO survey (ITP Winter Show 2026) — Google Apps Script.
 * Run once: script.google.com > New project > paste this > Run makePpomoSurvey > allow access.
 * It makes the Google Form and a response spreadsheet, then logs both links (View > Logs / Execution log).
 * Written with help from Claude.
 *
 * FoMO scale items: Przybylski, Murayama, DeHaan & Gladwell (2013), Computers in Human Behavior 29(4), 1841-1848.
 */
function makePpomoSurvey() {
  var FOMO_TYPES = ['Career / Portfolio', 'Plans & Hangouts', 'New AI / Tech', 'Trips & Vacations', 'Love / Dating', 'Stocks / Investing'];

  var form = FormApp.create('Ppomo FOMO Survey');
  form.setDescription(
    'Ppomo is a squishy companion that collects your FOMO.\n' +
    'This 3-minute survey helps us understand when and why FOMO hits. ' +
    'It is anonymous and only used for an NYU ITP student project.');
  form.setProgressBar(true);
  form.setCollectEmail(false);
  form.setAllowResponseEdits(false);
  form.setShowLinkToRespondAgain(false);
  form.setConfirmationMessage('Thank you! Ppomo is holding your FOMO. ✦ @ppomoisreal');
  try { form.setRequireLogin(false); } catch (e) { /* only exists for Google Workspace accounts */ }

  form.addCheckboxItem()
    .setTitle('I am 18 or older and agree that my anonymous answers can be used for this project.')
    .setChoiceValues(['I agree'])
    .setRequired(true);

  // ---- 1. Your FOMO ----
  form.addPageBreakItem().setTitle('Your FOMO');
  form.addCheckboxItem()
    .setTitle('Which kinds of FOMO hit you? (pick all)')
    .setChoiceValues(FOMO_TYPES).showOtherOption(true).setRequired(true);
  form.addMultipleChoiceItem()
    .setTitle('Which one hits you the hardest?')
    .setChoiceValues(FOMO_TYPES).showOtherOption(true).setRequired(true);
  form.addMultipleChoiceItem()
    .setTitle('How often do you feel FOMO?')
    .setChoiceValues(['Several times a day', 'About once a day', 'A few times a week', 'A few times a month', 'Rarely'])
    .setRequired(true);
  form.addCheckboxItem()
    .setTitle('When does it usually hit? (pick all)')
    .setChoiceValues(['Morning', 'Midday', 'Afternoon', 'Evening', 'Late night', 'Weekends']);
  form.addCheckboxItem()
    .setTitle('What usually sets it off? (pick all)')
    .setChoiceValues(['Scrolling social media', 'Group chats', 'Seeing friends\' plans or photos', 'News or headlines',
      'Work or school updates', 'Being alone', 'Comparing money or careers'])
    .showOtherOption(true);
  form.addParagraphTextItem()
    .setTitle('The last time you felt FOMO, what happened? (optional)');

  // ---- 2. FoMO scale ----
  form.addPageBreakItem().setTitle('How true is this of you?')
    .setHelpText('1 = Not at all true of me, 5 = Extremely true of me');
  form.addGridItem()
    .setTitle('FoMO scale')
    .setRows([
      'I fear others have more rewarding experiences than me.',
      'I fear my friends have more rewarding experiences than me.',
      'I get worried when I find out my friends are having fun without me.',
      'I get anxious when I don\'t know what my friends are up to.',
      'It is important that I understand my friends\' "in jokes".',
      'Sometimes, I wonder if I spend too much time keeping up with what is going on.',
      'It bothers me when I miss an opportunity to meet up with friends.',
      'When I have a good time it is important for me to share the details online.',
      'When I miss out on a planned get-together it bothers me.',
      'When I go on vacation, I continue to keep tabs on what my friends are doing.'])
    .setColumns(['1', '2', '3', '4', '5'])
    .setRequired(true);

  // ---- 3. Hands & Ppomo ----
  form.addPageBreakItem().setTitle('Your hands & Ppomo');
  form.addCheckboxItem()
    .setTitle('When you feel anxious, what do your hands do? (pick all)')
    .setChoiceValues(['Grab my phone and scroll', 'Squeeze a squishy or stress ball', 'Click a pen or a keycap fidget',
      'Play with my hair, nails or skin', 'Hold something soft', 'Nothing in particular'])
    .showOtherOption(true);
  form.addMultipleChoiceItem()
    .setTitle('Do you carry a character item (keychain, bag charm, plush)?')
    .setChoiceValues(['Every day', 'Sometimes', 'No']);
  form.addTextItem()
    .setTitle('Which characters or brands? (optional, e.g. Sanrio, Pop Mart)');
  form.addScaleItem()
    .setTitle('Would you carry Ppomo every day?')
    .setBounds(1, 5).setLabels('Never', 'Definitely');
  form.addMultipleChoiceItem()
    .setTitle('Later, Ppomo might ask: "You squeezed me a lot on Tuesday at 2pm. What happened?" How would that feel?')
    .setChoiceValues(['I would answer', 'Depends on when it asks', 'Too personal', 'I would ignore it'])
    .showOtherOption(true);
  form.addMultipleChoiceItem()
    .setTitle('Which FOMO did you pick at the booth?')
    .setChoiceValues(FOMO_TYPES.concat(['I did not play']));
  form.addParagraphTextItem()
    .setTitle('How did squeezing Ppomo feel? (optional)');

  // ---- 4. About you ----
  form.addPageBreakItem().setTitle('About you (optional)');
  form.addMultipleChoiceItem()
    .setTitle('Age')
    .setChoiceValues(['18-24', '25-34', '35-44', '45+', 'Prefer not to say']);
  form.addMultipleChoiceItem()
    .setTitle('Gender')
    .setChoiceValues(['Woman', 'Man', 'Non-binary', 'Prefer not to say'])
    .showOtherOption(true);

  var sheet = SpreadsheetApp.create('Ppomo FOMO Survey (responses)');
  form.setDestination(FormApp.DestinationType.SPREADSHEET, sheet.getId());

  Logger.log('Form for visitors: ' + form.getPublishedUrl());
  Logger.log('Edit the form: ' + form.getEditUrl());
  Logger.log('Responses sheet: ' + sheet.getUrl());
}
