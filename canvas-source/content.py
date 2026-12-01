"""All course content for the Venus and Adonis Canvas package, kept apart from the XML plumbing.
Passage text is never typed here: it is pulled from slidev/data/poem.json (the Folger text),
so the exam, answer key, and slides cannot disagree about wording or line numbers."""

COURSE = "Introduction to Shakespeare"
UNIT = "Venus and Adonis"

READINGS_MLA = [
    "Asals, Heather. “<i>Venus and Adonis</i>: The Education of a Goddess.” <i>Studies in English Literature, 1500–1900</i>, vol. 13, no. 1, 1973, pp. 31–51. <i>JSTOR</i>, https://doi.org/10.2307/449868.",
    "Bulfinch, Thomas. “VIII: Pygmalion—Dryope—Venus and Adonis—Apollo and Hyacinthus.” <i>Bulfinch’s Mythology</i>, 1867. Standard Ebooks, 2024, standardebooks.org/ebooks/thomas-bulfinch/bulfinchs-mythology/text/chapter-1-8.",
    "Duncan-Jones, Katherine. “Much Ado with Red and White: The Earliest Readers of Shakespeare’s <i>Venus and Adonis</i> (1593).” <i>The Review of English Studies</i>, vol. 44, no. 176, Nov. 1993, pp. 479+. <i>Gale Literature Resource Center</i>, link.gale.com/apps/doc/A14867765/LitRC.",
    "Shakespeare, William. <i>Venus and Adonis</i>. Edited by Barbara A. Mowat and Paul Werstine, Folger Shakespeare Library, shakespeare.folger.edu/shakespeares-works/venus-and-adonis/.",
]
READING_LINKS = {
    "Bulfinch (Standard Ebooks)": "https://standardebooks.org/ebooks/thomas-bulfinch/bulfinchs-mythology/text/chapter-1-8",
    "Duncan-Jones (Gale)": "https://link.gale.com/apps/doc/A14867765/LitRC?u=cclc_cerroccc&sid=bookmark-LitRC&xid=042f07c0",
    "Asals (JSTOR via library proxy)": "https://cerrocoso.idm.oclc.org/login?url=https://www.jstor.org/stable/449868",
    "Folger text of the poem": "https://www.folger.edu/explore/shakespeares-works/venus-and-adonis/read/",
}

# ---------------------------------------------------------------- exam Part I
# (id, first line, last line, speaker, situation, significance)
PASSAGES = [
    ("P1", 1, 6, "Narrator", "The opening stanza: dawn, Adonis rides to the hunt, Venus approaches.",
     "Chiasmus in line 4 (“Hunting he loved, but love he laughed to scorn”) states the plot and its reversal; Venus as a “bold-faced suitor” inverts Elizabethan courtship roles; the sun’s “purple-colored face” anticipates the purple flower (1168). Strong answers connect the role reversal to Duncan-Jones’s “rhetoric of courtship” or to Bulfinch’s mutual love."),
    ("P2", 31, 36, "Narrator", "Venus has just plucked Adonis from his horse and carries him under one arm.",
     "Venus as physical hunter and “Amazon” (Asals 42: the perfect lover as perfect warrior); the red/white contest begins: “She red and hot … He red for shame but frosty in desire” (Duncan-Jones lists 35–36). Comic tone; the “tender boy” stresses the age gap modern critics disliked."),
    ("P3", 109, 114, "Venus", "Her first long appeal: she boasts of having conquered Mars.",
     "Mars led “in a red-rose chain”: Asals reads the Mars–Venus union through Pico and Wind (beauty from contrariety, Harmony, amare/armare, 41–42). Ironic warning (“brag not”) that Adonis will indeed foil Love. Red-rose chain is also on Duncan-Jones’s red/white list."),
    ("P4", 115, 120, "Venus", "She begs a kiss: “Look in mine eyeballs.”",
     "Asals’s key early example: Venus begins with sight but draws the “wrong conclusion,” sliding from eyes to lips (touch) (34). Sets up the hierarchy-of-senses argument and the poem’s eye imagery (821–822, 952, 1129–1132)."),
    ("P5", 139, 144, "Venus", "Her self-blazon after listing what she is not (133–138).",
     "Venus denies age and offers her “smooth, moist hand” (touch). Duncan-Jones: Reynolds remembered these lines and heard an aging Queen protesting too much. Good answers note the defensive rhetoric and the lower senses (Asals 47)."),
    ("P6", 157, 162, "Venus", "She accuses Adonis of self-love.",
     "Narcissus “himself himself forsook”: self-regard as self-destruction, echoed in 763 (“So in thyself thyself art made away”) and in the boy who “beheld his shadow in the brook” (1099). Asals: one knows oneself only through another (44); compare Adonis’s “Before I know myself” (525)."),
    ("P7", 169, 174, "Venus", "Closing argument of her first appeal: the duty to breed.",
     "Procreation argument (cf. the Sonnets): the Earthly Venus who wants to generate beauty (Asals 47). Adonis later calls it “strange excuse … reason is the bawd to lust’s abuse” (791–792). Ending makes it literal: the flower as Adonis’s heir (1177–1184)."),
    ("P8", 211, 216, "Venus", "Frustrated, she insults Adonis as a statue.",
     "“Liveless picture … Statue contenting but the eye alone”: Pygmalion reversed (Bulfinch). Asals: the eye alone is what Neoplatonic love should be content with, and Venus at first is not (34). Couplet invokes male initiative as the norm of manhood."),
    ("P9", 229, 234, "Venus", "Venus encircles Adonis in her arms: the park conceit.",
     "Venus becomes the park and Adonis the deer: hunting imagery inverted; the couplet turns conceit into innuendo. Duncan-Jones: Henry Colling copied these lines into a commonplace book; the passage most loved by early readers."),
    ("P10", 409, 414, "Adonis", "His first real reply: he refuses love.",
     "“I know not love … Unless it be a boar, and then I chase it” foreshadows his death; “a life in death” is what Asals calls an “extremely significant misphrasing” (45): Ficino’s voluntary death of the lover. Adonis states the poem’s love/death paradox without understanding it."),
    ("P11", 433, 438, "Venus", "After first hearing his voice (427–432), she runs through the senses.",
     "Venus “explicitly traverses” the hierarchy (ears, eyes, touch, then smell and taste, 439–450): for Asals, the clearest sign of her ambiguous status as both Love and Lust at this point (35)."),
    ("P12", 523, 528, "Adonis", "He asks Venus to wait; night is falling.",
     "“Measure my strangeness with my unripe years. / Before I know myself, seek not to know me.” Youth and unripeness (fruit imagery, plucking). Asals: Adonis wants self-possession but refuses the only route to it, possession of self through another (44)."),
    ("P13", 607, 612, "Narrator, then Adonis", "After Venus’s failed “lists of love” (595–606).",
     "“She’s Love, she loves, and yet she is not loved”: Venus as allegorical Love (Asals 39); the line’s triple sense (goddess, lover, unloved). Adonis’s “you crush me” keeps the comedy of physical mismatch."),
    ("P14", 799, 804, "Adonis", "His speech on Love and Lust before he leaves her.",
     "Antitheses of Love vs. Lust (sunshine vs. tempest, spring vs. winter). Adonis’s moral position; Asals notes his claim that “Love to heaven is fled” (793) paradoxically anticipates Venus’s ascent (49). Strong answers ask whether the poem endorses his distinction."),
    ("P15", 943, 948, "Venus (to Death)", "Searching for Adonis, she rails at Death.",
     "“They bid thee crop a weed, thou pluck’st a flower” anticipates Venus cropping the flower (1175): love and death perform one gesture (Asals 44–45). The golden and ebon arrows echo the emblem of Death and Cupid exchanging darts (Whitney; Asals 50)."),
    ("P16", 1015, 1020, "Venus", "Believing Adonis alive, she recants her curses on Death.",
     "“Beauty dead, black chaos comes again”: Asals reads it as Neoplatonic cosmology (Love creates order out of Chaos, 40). Dramatic irony: she is about to discover the body (1027–1032). Tonal hinge between hope and elegy."),
    ("P17", 1111, 1116, "Venus", "Over the body, she imagines how the boar killed him.",
     "The boar as lover: “by a kiss thought to persuade him … the loving swine / Sheathed unaware the tusk in his soft groin.” Asals: “As the boar is a lover, Venus is a potential killer” (44); compare 1117–1118. Contrast Bulfinch’s boar, which simply gores."),
    ("P18", 1135, 1140, "Venus", "Her prophecy over the body: the curse on love.",
     "Etiological curse: love shall “find sweet beginning but unsavory end.” Asals: the prophecy is retrospective, naming the laws that governed her own story (49–50). Contrast Bulfinch’s annual mourning. The couplet-as-verdict replaces the couplet-as-joke."),
    ("P19", 1165, 1170, "Narrator", "Adonis’s body melts; the flower springs from his blood.",
     "“A purple flower … checkered with white,” resembling pale cheeks and drops of blood: the poem’s red/white palette resolved (Duncan-Jones). Shakespeare’s flower differs from Bulfinch’s anemone; compare Hyacinthus’s flower “inscribed with grief.”"),
    ("P20", 1183, 1188, "Venus", "She places the cropped flower in her bosom.",
     "“Lo, in this hollow cradle take thy rest”: Venus as mother of a rebirth (Asals 45–46), the Earthly Venus’s generation made literal (“next of blood”). Yet she will kiss the flower every minute: touch returns, the strongest counter-evidence to Asals’s ascent."),
]

# Shuffled order for the exam (fixed seed, so every export is identical).
PASSAGE_ORDER_SEED = 1593

PRACTICE = [(241, 246), (259, 264), (361, 366), (679, 684), (815, 820), (1027, 1032), (1129, 1134), (1189, 1194)]

PART1_RUBRIC = [
    ("Location", 1, "Exact line range (the six-line stanza or the lines quoted). Half credit within one stanza."),
    ("Context", 1, "Speaker and the dramatic moment: what has just happened, what follows."),
    ("Significance", 3, "Explains how the passage develops the poem (character, theme, imagery, tone, structure), with attention to specific words; full marks connect it to another passage or a course reading."),
]

# ---------------------------------------------------------------- exam Part II
PROMPTS = [
    ("The education of Venus",
     "Asals argues that Venus “begins as Lust but is fulfilled in Love” (31) and that the Neoplatonic hierarchy of the senses lets us measure that growth. Test this claim. Trace Venus through at least three phases of the poem and weigh the strongest counter-evidence (for example, the kisses promised in 1187–1188, or “Means to immure herself and not be seen,” 1194). Does the poem educate its goddess, or only exhaust her? Engage Duncan-Jones as at least one alternative account of Venus."),
    ("Revising the myth",
     "Using Bulfinch’s retelling as a control text close to Ovid, analyze two or three of Shakespeare’s most consequential changes (for example, Adonis’s refusal, Venus as hunter, the boar’s “kiss,” the plucked flower, or the curse on love). What do these changes do to the myth’s meaning? You may also use Bulfinch’s neighboring stories (Pygmalion, Dryope, Hyacinthus) as points of comparison. Engage at least one critic."),
    ("Much ado with red and white",
     "Duncan-Jones takes William Reynolds’s phrase seriously as a description of the poem. Trace red, white, and purple imagery from the opening stanzas to the metamorphosis (1165–1170), and argue how the color pattern tracks the movement from comedy to elegy that Asals describes. Where does red stop meaning a blush and begin to mean blood, and why does that shift matter?"),
    ("Desire, power, and the reader",
     "Venus woos “like a bold-faced suitor” (6) and “governed him in strength though not in lust” (42); readers across four centuries have adored, mocked, and condemned her. Using Duncan-Jones’s history of the poem’s readers and Asals’s account of the Renaissance warrior-lover, analyze how the poem represents gendered power in desire, and assess what the history of its readers reveals, or conceals, about that representation. Keep claims about reception distinct from claims about meaning."),
    ("Love, death, and the boar",
     "“Had I been toothed like him, I must confess, / With kissing him I should have killed him first” (1117–1118). Asals argues that love is “a kind of Death” and that Venus is both kin to the boar and its enemy. Analyze the poem’s argument about desire and violence through its hunting imagery (the park and deer, 229–240; the hare Wat, 679–708; the boar), the arrows of Love and Death (947–948), and the ending. Is love in this poem “a life in death” (413), or simply death?"),
]

ESSAY_RUBRIC = [
    ("Thesis and argument", 6, "An arguable, specific thesis that answers the prompt and develops across the essay rather than repeating."),
    ("Close reading and evidence", 7, "At least four passages from the poem, cited by line number, analyzed at the level of word, image, and form (stanza, couplet)."),
    ("Engagement with criticism", 6, "Uses at least two course readings accurately; tests, extends, or disputes them rather than only summarizing."),
    ("Organization", 3, "Paragraphs advance the argument; transitions show logical relationships."),
    ("MLA and mechanics", 3, "Correct in-text citations (line numbers for the poem; page numbers for Asals; author only for Duncan-Jones and Bulfinch); MLA Works Cited; clean prose."),
]

# ---------------------------------------------------------------- reading checks
# (question, [correct, distractor, distractor, distractor], feedback)
CHECKS = {
    "Bulfinch": [
        ("In Bulfinch’s retelling, what first makes Venus fall in love with Adonis?",
         ["She is accidentally wounded by one of Cupid’s arrows.", "Adonis offers sacrifices at her altar in Cyprus.", "Jupiter commands her to protect the youth.", "She hears Adonis sing while hunting."],
         "Venus, playing with Cupid, is grazed by an arrow; before the wound heals she sees Adonis."),
        ("How does Bulfinch’s Venus change her habits to stay near Adonis?",
         ["She dresses like the huntress Diana and hunts only game that is safe to hunt.", "She transforms herself into a deer to lure him.", "She forbids him to hunt at all and keeps him in Cyprus.", "She joins him in hunting wolves and bears."],
         "She hunts hares and stags but “keeps clear of the wolves and bears.”"),
        ("Which story does Venus tell Adonis to explain her hatred of fierce beasts?",
         ["Atalanta and Hippomenes, who were turned into lions", "Pygmalion and his ivory statue", "Apollo and Hyacinthus", "Dryope and the lotus plant"],
         "Atalanta and Hippomenes were changed into lions for their ingratitude to Venus."),
        ("What flower springs from Adonis’s blood in Bulfinch’s version?",
         ["The anemone, or wind-flower, red like the pomegranate", "A purple flower checkered with white", "The hyacinth, inscribed with “Ah! ah!”", "A lotus with purple flowers"],
         "Venus sprinkles nectar on the blood; the short-lived anemone appears. Shakespeare’s flower (1168) is different."),
        ("In the same chapter, why does Dryope turn into a tree?",
         ["She picks flowers from a lotus that was the transformed nymph Lotis, and the plant bleeds.", "She refuses the love of Apollo.", "She boasts that her child is more beautiful than Venus.", "She trespasses in Diana’s grove."],
         "Her innocent plucking wounds a transformed nymph; compare Venus cropping the flower (1175)."),
        ("What kills Hyacinthus?",
         ["A quoit (discus) thrown by Apollo, which some said Zephyrus blew off course", "A boar during a hunt", "An arrow shot by Cupid", "A fall from Apollo’s chariot"],
         "Bulfinch adds that the jealous west wind, Zephyrus, may have diverted the quoit."),
    ],
    "Duncan-Jones": [
        ("Who was William Reynolds?",
         ["An Elizabethan soldier and compulsive letter-writer whose 1593 letter records an early response to the poem", "The printer who first published Venus and Adonis", "A Cambridge student who copied the poem into a commonplace book", "Shakespeare’s patron before the Earl of Southampton"],
         "Reynolds served with Drake and Leicester; his letters survive among Burghley’s papers."),
        ("In Reynolds’s reading, whom does Venus represent?",
         ["Queen Elizabeth", "The Earl of Southampton", "Reynolds’s mother", "Mary, Queen of Scots"],
         "He writes that “the queene represents the person of Venus,” casting himself as Adonis."),
        ("What does Reynolds’s phrase “much ado with redde & whyte” capture, according to Duncan-Jones?",
         ["The pervasive red-and-white color imagery of the poem", "The Wars of the Roses", "The red and white robes of the court", "The poem’s printed red-and-black title page"],
         "Duncan-Jones traces the colors from “Rose-cheeked Adonis” (3) to the purple flower checkered with white (1168)."),
        ("Which early imitator, according to Duncan-Jones, made Adonis stand for Shakespeare himself?",
         ["Thomas Edwards", "Michael Drayton", "Richard Barnfield", "Gabriel Harvey"],
         "In the envoy to Narcissus, Edwards’s “Adon” is the poet whom Love herself adores."),
        ("What does the character Gullio do in The Return from Parnassus?",
         ["Woos his mistress in “pure Shakespeare” and vows to sleep with Venus and Adonis under his pillow", "Attacks the poem as immoral before the university", "Prints a pirated edition of the poem", "Writes a sequel about the mother of Adonis"],
         "The parody shows how widely young readers used the poem as a wooing manual."),
        ("How does Duncan-Jones characterize modern critics such as Coleridge, C. S. Lewis, and F. T. Prince?",
         ["They recoiled from the poem’s depiction of female desire, unlike its Elizabethan readers.", "They praised it as Shakespeare’s finest work.", "They read it as a political allegory of the Armada.", "They argued that Shakespeare did not write it."],
         "She suggests male critics seemed “threatened” by Venus’s physicality."),
    ],
    "Asals": [
        ("What is Asals’s central claim about Venus?",
         ["Venus develops from Lust to Love, as the Neoplatonic hierarchy of the senses shows.", "Venus is a static figure of lust from beginning to end.", "Venus is an allegory of Queen Elizabeth.", "Venus represents Death, and the boar represents Love."],
         "What Venus feels “begins as Lust but is fulfilled in Love” (31)."),
        ("In the Neoplatonic hierarchy Asals uses, which sense is highest?",
         ["Sight", "Touch", "Taste", "Smell"],
         "Castiglione calls it “the virtue of seeing”; hearing comes next; the other senses are “blind.”"),
        ("According to Asals, when does Venus commit to the highest sense?",
         ["When night hides Adonis from her sight (821–822)", "When she first kisses him (535–540)", "When she pulls him from his horse (30)", "When the horses run off (259–264)"],
         "“Fold in the object that did feed her sight.”"),
        ("Why does Asals associate the boar with lust?",
         ["It is blind: it never sees Adonis’s beauty.", "It is the god Mars in disguise.", "It is sent by Diana.", "It speaks with Venus’s voice."],
         "“Thou hast no eyes to see” (939); the boar’s “downward eye” (1106)."),
        ("Which phrase of Adonis’s does Asals call “an extremely significant misphrasing”?",
         ["“a life in death” (413)", "“Measure my strangeness with my unripe years” (524)", "“Love comforteth like sunshine after rain” (799)", "“You crush me. Let me go.” (611)"],
         "Ficino calls love a voluntary death in which the lover lives again in another (45)."),
        ("What are Ficino’s “two Venuses,” as Asals uses them?",
         ["A heavenly Venus who contemplates divine beauty and an earthly Venus who generates beauty in the world", "A young Venus and an old Venus", "Venus of Cyprus and Venus of Paphos", "Venus before Mars and Venus after Mars"],
         "Both are “honorable”; Asals argues Venus discovers the heavenly Venus by the end (47–49)."),
    ],
}

ACTIVITY_RUBRIC_20 = [
    ("Textual precision", 6, "Every claim is tied to a passage with accurate line numbers (Folger) or a reading with correct citation."),
    ("Analysis", 8, "Explains effects and significance, not only what happens; makes connections across the poem."),
    ("Use of readings", 4, "Draws accurately on the assigned reading(s) for the day."),
    ("Completeness and MLA", 2, "All parts complete; MLA citations correct."),
]

# ================================================================ two-day in-class exam (Hapara)
# Extra passages for the make-up bank: (id, first, last, speaker, situation, significance)
MAKEUP_EXTRA = [
    ("M1", 343, 348, "Narrator", "Venus approaches the sulking Adonis after the horses bolt.",
     "“How white and red each other did destroy!” (346): the color war now plays across Venus’s face, not Adonis’s; on Duncan-Jones’s red-and-white list. The narrator’s “O, what a sight” makes the reader a spectator, keeping the comic distance of the first movements."),
    ("M2", 589, 594, "Narrator", "Venus hears that Adonis will hunt the boar tomorrow.",
     "At the word “boar” she pales “like lawn being spread upon the blushing rose”: red giving way to white foreshadows death. Her collapse pulls him down onto her (594), and the next stanzas (595–600) turn foreboding into erotic farce, a sharp mix of tones."),
    ("M3", 1063, 1068, "Narrator", "Venus stares at the wound on Adonis’s body.",
     "Her sight is so intense it makes the wound “seem three”; Asals cites this as the final power of Venus’s sight (36). But “the eye mistakes, the brain being troubled,” so sight here is unreliable, which complicates Asals’s ladder."),
    ("M4", 1075, 1080, "Venus", "Lament over the body.",
     "“What face remains alive that’s worth the viewing? / Whose tongue is music now?” Venus remembers Adonis through sight and hearing, the higher senses (Asals 34); “true sweet beauty lived and died with him” moves from one body to universal beauty (Asals 49)."),
]

# Passage banks: 8 per sitting, each spanning the whole poem. Students answer 4.
BANK_DAY7 = ["P1", "P3", "P6", "P9", "P10", "P13", "P16", "P19"]
BANK_DAY8 = ["P2", "P4", "P8", "P11", "P14", "P15", "P17", "P20"]
BANK_MAKEUP = ["P5", "P7", "P12", "P18", "M1", "M2", "M3", "M4"]

# In-class essay prompts (about 30 minutes, 500–700 words). Students first see these in the room.
PROMPTS_DAY7 = [
    ("Revising the myth",
     "Using Bulfinch’s retelling as a control text close to Ovid, analyze two of Shakespeare’s most consequential changes to the myth (for example, Adonis’s refusal, Venus as hunter, the boar’s “kiss,” the cropped flower, or the curse on love). What do these changes do to the story’s meaning?"),
    ("Much ado with red and white",
     "Duncan-Jones takes Reynolds’s phrase “much ado with red and white” seriously. Trace the poem’s red, white, and purple imagery through three moments, early, middle, and late, and argue what the pattern shows about the poem’s movement from comedy toward elegy. Where does red stop meaning a blush and begin to mean blood?"),
]
PROMPTS_DAY8 = [
    ("The education of Venus",
     "Asals argues that Venus “begins as Lust but is fulfilled in Love” (31). Test this claim using passages from three phases of the poem, including the strongest counter-evidence you can find. Does the poem educate its goddess?"),
    ("Desire, power, and the reader",
     "Venus woos “like a bold-faced suitor” (6) and “governed him in strength though not in lust” (42). Drawing on Duncan-Jones’s history of the poem’s readers or Asals’s Renaissance warrior-lover, analyze how the poem represents power in desire, keeping claims about readers distinct from claims about meaning."),
    ("Love, death, and the boar",
     "“Had I been toothed like him, I must confess, / With kissing him I should have killed him first” (1117–1118). Analyze the poem’s argument about desire and violence through its hunting imagery and its ending. Is love here “a life in death” (413), or simply death?"),
]
PROMPTS_MAKEUP = [
    ("The narrator’s sympathies",
     "Asals observes that the narrator calls Adonis “testy” (319), “silly” (467), and a “poor fool” (578). Analyze how the narrator’s comments shape our sympathies and the poem’s tone, using at least three passages from different parts of the poem."),
    ("The art of persuasion",
     "Duncan-Jones shows that early readers treated the poem as a rhetoric of courtship. Compare two of Venus’s arguments (for example, 157–174, 229–240, or 751–768) with Adonis’s reply on Love and Lust (787–810). Who wins the argument, and does the poem’s ending change your answer?"),
]

STUDY_THEMES = [
    "Shakespeare’s revision of the myth (Bulfinch’s version and its neighboring stories)",
    "Color imagery and the poem’s shift in tone",
    "Venus’s development and the Neoplatonic hierarchy of the senses (Asals)",
    "Gender, power, and the poem’s readers (Duncan-Jones; Asals on the warrior-lover)",
    "Love, death, hunting, and the boar",
    "The narrator and the rhetoric of persuasion",
]

INCLASS_ESSAY_RUBRIC = [
    ("Thesis", 7, "A specific, arguable claim that answers the prompt."),
    ("Close reading and evidence", 10, "At least three passages from the poem, cited by line number, analyzed at the level of word, image, and form."),
    ("Engagement with a reading", 7, "Uses at least one course reading accurately and does something with it: tests, extends, or disputes it."),
    ("Organization", 3, "Paragraphs advance the argument."),
    ("Citation and clarity", 3, "Line numbers for the poem; (Asals 39), (Duncan-Jones), (Bulfinch); clear prose. No Works Cited required in class."),
]
