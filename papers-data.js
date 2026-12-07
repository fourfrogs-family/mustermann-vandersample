/* Newspapers (Discoveries). Halley, 7 Dec 2026, 3:16 pm PT: a real newspaper carousel for the example archive, from her
   and Clint's clippings, "edit the words to match the history of the different demo family lines while keeping the exact
   style and heart of the article".
   Every paper, person and article here is made up for the example family. No real person's name, place of burial or
   scan is used. "model" says which kind of clipping each one follows (for the build team; not shown):
   - Halley's archive: four public-domain clippings (1823, 1887, 1902, 1907, 1914) were followed closely in form.
   - The 1931 wire story, the 1941 obituary and Clint's songbird feature were followed for their kind and heart only;
     the words are new. Nothing from the held 1966 and 1997 obituaries, or from Clint's 2009 and 2011 obituaries.
   Fields: b branch, y year, mast, date, vol, price, head, deck, body (paragraphs), note (shown under the clipping),
   who (people ids on the Wheel). */
window.DISCOVERY_PAPERS = [
  { b: "tresample", y: 1893, mast: "Keweenaw Lantern", date: "Calumet, Mich., Friday, 15 December 1893", vol: "XIV", price: "2¢",
    head: "A Sneak Thief", deck: "Two pasties and a note for $12.40 taken",
    body: ["On Wednesday the house of Matti Koski, on the Red Jacket road a mile north of the shaft, was entered by a sneak thief while Mr. and Mrs. Koski were at the Finnish church. The thief took a number of articles of little value, among them two pasties of Mrs. William Tresample’s make, which the Koskis had been saving for supper, and a wallet containing a note for $12.40 signed by William Tresample.",
      "A boy sledding near by saw the rascal leave and gives this description: a young man, eighteen to twenty years of age; light hair; smooth face; a red muffler, a short coat, a cap pulled low, and a pair of rubber boots several sizes too large for his feet. He went off toward Laurium, eating. People down the road may look out for him."],
    note: "", who: ["P403", "P404"], model: "Halley's archive, 1887 'A Sneak Thief' (public domain)" },

  { b: "lefaux", y: 1895, mast: "Levee Crier", date: "New Orleans, La., Saturday, 28 December 1895", vol: "XXXI", price: "5¢",
    head: "An Early Resident Dies", deck: "Mrs. Odile Lefaux, of the old French families of the Third District",
    body: ["Thursday afternoon occurred the funeral of Mrs. Odile Lefaux, widow of Joseph Lefaux, one of the old French residents of the Third District. The last rites were performed at St. Augustine’s, and the pall bearers were Messrs. A. Boudreaux, J. Picard, H. Marchand, L. Fontaine, E. Roussel and P. Dupuy.",
      "Odile Schaeffer was born of Alsatian parentage on July 7, 1831, in the wine country near Colmar. In the spring of 1850 she came to this city, and here she was united in marriage with Joseph Lefaux, who preceded her to the Great Beyond. Of her children, Louis, of St. Louis, and Miss Célestine Lefaux, of this city, survive. She was a great hand at correcting other people’s French, and is mourned by all who were corrected."],
    note: "The paper says she came in 1850. The ship’s list says 1852, so the paper was probably working from memory.",
    who: ["P208", "P207", "P203"], model: "Halley's archive, 1914 'An Early Settler Dies' (public domain)" },

  { b: "vandersample", y: 1907, mast: "Rock River Anvil", date: "Moline, Ill., Saturday, 6 April 1907", vol: "XXII", price: "1¢",
    head: "List of Letters", deck: "Remaining in the Moline post office, week ending April 6",
    body: ["LIST OF LETTERS remaining uncalled for in the post office at Moline, Ill., for the week ending April 6, 1907.",
      "Ladies’ list: Mrs. Ida Carlson, Miss Hilda Nyberg, Mrs. J. P. Swanson.",
      "Gentlemen’s list: Oscar Lind, Frank Peterson, Gust Wahlberg.",
      "Foreign: Remi Vandersample (Belgium, two).",
      "Persons calling for any of the above will please say “advertised.” — A. B. HOLM, P. M."],
    note: "Two letters from home, waiting for the first Vandersample to cross.", who: ["P301"],
    model: "Halley's archive, 1823 list of letters (public domain)" },

  { b: "mustermann", y: 1912, mast: "Marion County Pippin", date: "Salem, Ore., Tuesday, 19 March 1912", vol: "VII", price: "5¢",
    head: "Salem Heights", deck: "From our correspondent",
    body: ["Salem Heights, Ore., March 15.—To The Pippin: The Grange will give an oyster supper on the 23rd.",
      "Miss Edna Fry is home from Monmouth for the spring term.",
      "Jas. Whitcomb has refused $300 for his bay team.",
      "The rain has kept everyone in but the ducks.",
      "Mrs. A. L. Porter has gone to Portland to visit her sister.",
      "The Bethel road is very bad below the creek.",
      "Fred Ober has set out another forty acres of prunes.",
      "Otto Mustermann, lately of Texas, has bought a team of mules. — Cor. H."],
    note: "", who: ["P101", "P102"], model: "Halley's archive, 1907 Fairview column (public domain)" },

  { b: "mustermann", y: 1932, mast: "Guadalupe Courier", date: "New Braunfels, Tex., Tuesday, 17 May 1932", vol: "LI", price: "3¢",
    head: "Golden Wedding", deck: "Groom, 73, leads the first waltz",
    body: ["Fifty years to the month after their wedding in this city, Mr. and Mrs. August Brandt kept their golden anniversary on Sunday at the Sängerhalle, where friends of half a century filled every chair. The Liedertafel sang the old songs, and when the band struck up, Mr. Brandt, who is 73, led his bride out for the first waltz and was not winded at the end of it.",
      "Mrs. Brandt came over from Oldenburg alone in 1881, at eighteen, on a ticket Mr. Brandt sent her with his proposal. She says she has never once regretted the fare. Their daughter, Mrs. Otto Mustermann, came from Salem, Oregon, with her family for the day. Supper followed, and the dancing went on until the lamps were turned down."],
    note: "", who: ["P105", "P106", "P102"], model: "Halley's archive, 1902 sixtieth-anniversary clippings (public domain)" },

  { b: "tresample", y: 1948, mast: "Keweenaw Lantern", date: "Calumet, Mich., Tuesday, 30 November 1948", vol: "LXIX", price: "5¢",
    head: "Story of a Songbird", deck: "Calumet woman, 84, still sings every verse",
    body: ["CALUMET — Mrs. Jane Tresample turned 84 on Tuesday, and spent the morning teaching the Methodist choir a Cornish carol none of them had heard of.",
      "She came from Camborne in 1887 to marry William Tresample, a miner who had gone ahead, and she says she sang most of the way across. “The choir books never had all the verses,” she said. “So I kept them in my head.” She still does: eleven carols, four verses each, word for word.",
      "Her son Thomas, of Calumet, says the singing was never the hard part. The hard part was the pasties, which she made for the mine for forty years and for the church suppers ever since. “She won’t write the recipe down either,” he said.",
      "Her granddaughter, Mrs. Henry Vandersample, telephoned from Moline at noon. The two of them sang the first verse of “Hark the Glad Sound” down the line, and the operator stayed on to listen."],
    note: "", who: ["P404", "P401", "P400"], model: "Clint's archive, a songbird feature (kind and heart only; new words)" },

  { b: "lefaux", y: 1966, mast: "Riverfront Ledger", date: "St. Louis, Mo., Wednesday, 6 April 1966", vol: "XCII", price: "10¢",
    head: "M. Lefaux", deck: "Cooper’s son, corporal in France",
    body: ["ST. LOUIS — Marcel Lefaux, 76, died at his home here Monday. He served in France in 1918, where he was made a corporal for being the only man in his company who could read the road signs.",
      "Surviving are the widow, Margaret; a daughter, Mrs. June Mustermann; grandchildren; and his mother-in-law, Mrs. Catherine Thill, 100, of this city, who attended the service and is reported to have given the undertaker directions.",
      "Funeral arrangements were in the care of the Duval funeral home."],
    note: "One line ties the Lefaux, Thill and Mustermann families together, and his mother-in-law outlived him by nine months.",
    who: ["P201", "P202", "P200", "P206"], model: "Halley's archive, 1941 obituary (kind and heart only; new words)" },

  { b: "vandersample", y: 1979, mast: "Rock River Anvil", date: "Moline, Ill., Monday, 2 July 1979", vol: "XCIV", price: "20¢",
    head: "Moline Woman Dies, Age 91", deck: "Came from Flanders in 1920",
    body: ["MOLINE, Ill. (AP) — Until two weeks ago, her neighbors say, Mrs. Elodie Vandersample never spent a night in a hospital. On Saturday she died at the age of 91.",
      "She came from Belgium in 1920 with her husband, Charles, whom she married at Roeselare the year before. He worked for many years at the plow works and died in 1961. A son, Henry Vandersample, of Moline, survives."],
    note: "She was 83. Somewhere between the family and the wire, the age grew by eight years.",
    who: ["P302", "P301", "P300"], model: "Halley's archive, 1931 wire story (kind and heart only; new words)" }
];
