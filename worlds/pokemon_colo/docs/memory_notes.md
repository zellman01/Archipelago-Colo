# Pointer 0x8047ADB8
This is a list of memory bit flags, and their associated ID to call them with checkTrue and checkFalse in the cms scripts

ID 9B0 is the in combat flag that is set for every combat (unsure completely what address it is)

The ID is stored in register r3 at the start of the SetTrue (0x80190528) and SetFalse (0x801903b0) functions in the code

## +0x1BDBD

- b2: Colosseum fight? (2487)

## +0x1BDC3
Possibly the temp flag address for the game?

- b0: Rider Nover Defeated (2862)
- b1: St. Performer Diogo Defeated (2863)
- b2: Rider Leba Defeated (2864)
- b3: Bandana Guy Divel Defeated (2865)
- b4: Rider Vant Defeated (2866)
- b5: Roller Boy Lon Defeated (2867)
- b7: ? (in Pregym somewhere) (3589)

## +0x1BDEC

- b0: Talk to person in pregym to get Strategy Memo (1165)
- b2: Talked to Justy for Pregym fights (2453)

## +0x1BDED

- b2: Justy fight starting (1053)

## +0x1BDF6

- b5: Hunter Doken defeated rematch (3565)
- b6: Mirake B defeated (3586)

## +0x1BE5C

- b0: Agate Village Chest 2 (172)
- b7: Ein File C Get (179)

## +0x1BE5D

- b0: Pyrite Cave Chest 11 (164)
- b1: Pyrite Cave Chest 5 (165)
- b2: Pyrite Cave Chest 7 (166)
- b3: Pyrite Cave Chest 6 (167)
- b4: Pyrite Cave Chest 8 (168)
- b5: Pyrite Cave Chest 10 (169)
- b6: Ein file H Get (170)
- b7: Agate Village Chest 1 (171)

## +0x1BE5E

- b0: Pyrite Building Chest 3 (156)
- b1: Pyrite Building Chest 1 (157)
- b2: Pyrite Building Chest 2 (158)
- b3: Ein file S Get (159)
- b4: Pyrite Cave Chest 1 (160)
- b5: Pyrite Cave Chest 2 (161)
- b6: Pyrite Cave Chest 3 (162)
- b7: Pyrite Cave Chest 4 (163)

## +0x1BE61

- b2: F-Disk get (198)

## +0x1BE62

- b5: Agate Village Chest 3 (193)
- b6: Agate Village Chest 4 (194)
- b7: Ein File P Get (195)

## +0x1BEC4

- b0: Access Phenac City enabled (991)
- b1: Phenac city initial cutscene started (992)
- b2: Rui in bag start (993)
- b3: Shady Guy Folly Fight Started (994)
- b4: Shady Guy Folly Defeated (995)
- b5: Rui joins (996)
- b6: Show Rui in travel animation (997)
- b7: Talked to Phenac Colosseum attendant after mayor (998)

## +0x1BEC5

- b3: Rui is driven away by Folly and Trudly (986)
- b4: TV in train station finished (first TV cutscene) (987)
- b5: Left train station (988)
- b6: Willie fight started (989)
- b7: Defeated Willie (990)

## +0x1BEC8

- b0: Ran after Sylva after angry cutscene
- b3: Gear stolen (1027)
- b4: Talked to gear operator after gear stolen (1028)
- b5: Finished talking to gear operator (1029)
- b7: Grabbed windmill gear (1031)

## +0x1BEC9

- b0: Pregym battles done (not Justy) (1015)
- b1: Access Pyrite Town Enabled (1016)
- b5: Went into hidden room in Duking's office (1021)
- b7: Sylvia mad at Duking cutscene (1023)

## +0x1BECA

- b0: Roller Boy Kaib Defeated (1007)
- b1: Get Strategy Memo (1008)
- b2: Pregym trainer fights enabled (1009)
- b3: Pregym fights started (1010)
- b4: Pregym Trainer Botan defeatd (1011)
- b5: Pregym Trainer Liqui defeated (3828)
- b6: Pregym Trainer Dugo defeated (1013)
- b7: Pregym Trainer Gwin defeated (1014)

## +0x1BECB

- b0: ? (999)
- b1: Bartender gives 5 Pokeballs (1000)
- b2: Told something is happening in the Mayor's house in Phenac (1001)
- b3: Miror B cutscene in Mayor's house start (1002)
- b5: Defeated one of Verde, Rosso or Bluno in Phenac (1004)
- b6: Left Phenac outside (M1_out map) with Rui (1005)
- b7: ?

## +0x1BECC

- b0: Cipher Peon Doven runs off (1057)
- b1: Cipher Peon Silton defeated (1058)
- b2: Cipher Peon Silton runs off (1059)
- b3: Cipher Peon Kass falls from the ceiling (1060)
- b4: Cipher Peon Kass defeated (1061)
- b5: Cipher Peon Kass runs off (1062)
- b6: Eagun and Cipher Peon Skrub fight over (1063)
- b7: Skrub cutscene done, about to start fight (1064)

## +0x1BECD

- b0: Fateen Cutscene Done (Changes Pyrite town description) (1048)
- b1: Enter Pyrite jail cutscene done (1049)
- b2: Talked to Willie for rematch (1050)
- b3: Trainer Willie defeated rematch (1051)
- b7: Agate Village intro cutscene (1056)

## +0x1BECE

- b0: Miror B appears on TV with saving Silva (1040)
- b1: Saving Silva cutscene ended (1041)
- b2: Hunter Doken defeated (1042)
- b3: Miror B Defeated (Pyrite Cave) (1043)
- b4: Miror B leaves cutscene done (1044)
- b5: Get Plusle back from Miror B (1045)
- b6: Leave Pyrite Cave cutscene (1046)
- b7: Give Duking the PDA number (1047)

## +0x1BECF

- b1: Pyrite Colosseum R0 Win (1033)
- b2: Taken to Pyrite Building (1034)
- b3: Duking leaves Pyrite Building (1035)
- b4: First bit of cutscene at top of Pyrite building (1036)
- b5: Miror B Peon Reath defeated (1037)
- b6: Miror B Peon Ferma defeated (1038)
- b7: Reath and Ferma leave the area (1039)

## +0x1BEC3

- b0: Cipher Peon Skrub defeated by player (1065)

## +0x1BED2

- b0: Talk to Vander after Dakim fight (1073)
- b1: 1st Vander cutscene over (1074)
- b2: Get time flute (1075)

## +0x1BED3

- b1: Learn of Celebi's lore (1066)
- b2: Obtain Small Tablet (1067)
- b3: Wes gets first email (1068)
- b4: TV Broadcast 4 (1069)
- b5: Access Mt. Battle (1070)
- b6: Visited Mt. Battle for the first time (1071)

## +0X1BFFC

- b0: Cipher Admin Dakim fight start?

## +0x1C084

- b0: Gear spawn (3457)
- b1: Pyrite Cave Chest 9 (2258)

## +0x1C085

- b7: Start cutscene ended (2256)

## +0x1C0E4

- b2: Pregym challenge suspended (2452)
- b3: Saved Rui from the bag (2454)

## +0x1C0E8

- b0: Cipher Peon Kison defeated (2496)
- b4: Rui talks about Pyrite Town having a secret (2503)
- b5: Cutscene after being brought in the Pyrite Building ended (2504)

## +0x1C0E9

- b1: St. Performer Notrz defeated (2489)
- b2: Rider Riden defeated (2490)
- b3: Rider Kimit defeated (2491)
- b4: Cipher Peon Berin defeated (2492)
- b5: Hunter Weeg defeated (2493)
- b6: Hunter Telia defeatd (2494)

## +0x1C0EA

- b0: Finished cutscene talking to Es Cade in Mayor's House (2468)
- b3: Miror B. Peon Trudly defeated (2481)
- b4: Miror B. Peon Trudly fight start (2482)
- b6: Miror B. Peon Folly Defeated (2484)

## +0x1C0EB

- b2: Talk to lady in Phenac City shop (2462)
- b4: Rogue Cail Defeated (2464)
- b6: Nascour cutscene in Phenac ended (2466)
- b7: ? (2467)

## +0x1C0EC

- b6: Miror B cutscene before fight finish

## +0x1C0ED

- b0: Enabled Cail fight (2523)
- b2: Hunter Drovic defeated (2525)
- b4: Enable Agate Village (2527)

## +0x1C0EE

- b0: Defeated Rosso (2515)
- b1: Defeated Bluno (2516)
- b5: Entered jail in Pyrite (2520)

## +0x1C0EF

- b7: Defeated Verde (2514)

## +0x1C0F0

- b0: Entered the train for the first time (2565)
- b1: TV Cutscene repeat of first broadcast (2566)
- b2: TV Cutscene 2nd broadcast (2567)
- b3: TV Cutscene 3rd broadcast (Miror B crimelord broadcast) (2568)
- b5: Miror B Cutscene after Cail (2762)

## +0x1C0F1

- b0: Bandana Guy Geats defeated (2557)
- b1: Hunter Geare Defeated (2558)
- b2: Bodybuilder Akmin Defeated (2559)
- b3: Bandana Guy Loba Defeated (2560)
- b4: Rider Raleen defeated (2561)
- b5: Hunter Tura defeated (2562)
- b6: Hunter Toti defeated (2563)
- b7: Bodybuilder Elidi defeated (2564)

## +0x1C0F2

- b6: Chaser Kai defeated (2555)
- b7: Roller Boy Pike Defeated (2556)

## +0x1C0F6

- b0: Cipher Peon Doven defeated (2581)
- b1: Eagun cutscene done after Relic Forest (2582)
- b2: Duking in windmill cutscene done (2583)
- b4: About to enter Mt. Battle (2585)
- b5: Rider Turo defeated (2586)
- b6 ? (related to Bluno) (2588)

## +0x1C0F7

- b7: Eagun runs to Relic Forest (2580)

## +0x1C0FC

- b1: Chaser Maiz defeated (2660)
- b2: Hunter Valen defeated (2661)
- b3: Rider Twan defeated (2662)
- b4: Chaser Rehan defeated (2663)
- b5: Bandana Guy Noxy defeated (2664)
- b6: Roller Boy Evat defeated (2665)
- b7: Rider Derid defeated (2666)

## +0x1C0FE

- b5: Visited the Construction Site cutscene (2648)
- b6: Access to Construction Site (2649)
- b7: ???

## +0x1C102

- b5: Cipher Admin Dakim defeated (2678)

## +0x1C103

- b0: Hunter Zalo defeatd (2667)
- b1: Rider Sosh defeated (2668)
- b2: Hunter Meli defeated (2669)
- b3: Chaser Mela defeated (2670)
- b4: Cipher Peon Sema defeated (2671)
- b5: St. Performer Simes defeated (2672)

## +0x1C106

- b1: ? (2706) (related to defeating Rosso)

## +0x01C110

- b4: Gear cutscene done (2743)
- b5: Windmill spinning cutscene done (2744)

## +0x1C11B

-b5: ? (2786)

## +0x01C115

- b2: TV in station cutscene started (2766)
- b3: Rui cutscene in Phenac ended (2767)
- b7: Leave Pyrite Town after Miror B? (2771)

## +0x1C118

- b0: TM 06 Get (2807)
- b1: Entering station cutscene ended (2808)
- b3: Go back to Eagun's house after Relic Forest (2810)

## +0x1C11E

- b6: Team Snagem Wakin (Phenac) defeated (2832)

## +0x1C11F

- b2: Visited Agate Village (2814)

## +0x1C121

- b0: Dakim cutscene over in Mt. Battle (2872)
- b1: Changed area map after defeating Miror B? (2874)
- b2: ? (2875)

## +0x1C122

- b3: Cutscene after getting small tablet (2860)
- b4: Phenac Colosseum R4 Win (2868)
- b5: Phenac Colosseum R3 Win (2869)
- b6: Phenac Colosseum R2 Win (2870)
- b7: Phenac Colosseum R1 Win (2871)

## +0x1C123

- b0: Pyrite Jail Cutscene 2 (2853)

## +0x1C124

- b1: Rich Boy Flitz fight start (2924)
- b2: Roller Boy Greb fight start (2925)
- b3: Athlete Adel fight start (2926)
- b4: Cooltrainer Rewn fight start (2927)
- b5: Guy Lang fight start (2928)
- b6: Athlete Bilal fight start (2929)
- b7: Fun Old Lady Oris fight start (2930)

## +0x1C125

- b0: Pregym Botan fight start (2915)
- b1: Pregym Liqui fight start (2916)
- b2: Pregym Dugo fight start (2917)
- b3: Pregym Gwin fight start (2918)
- b4: Team Snagem Wakin (Phenac) Fight Start (2919)

## +0x1C126

- b6: Fun Old Man Drig fight started (2913)
- b7: Roller Boy Kaib Fight Started (2914)

## +0x1C128

- b0: Bandana Guy Loba fight started (2955)
- b1: Rider Raleen fight started (2956)
- b2: Hunter Tura fight started (2957)
- b3: Hunter Toti fight started (2958)
- b4: Bodybuilder Elidi fight started (2959)
- b5: Miror B Peon Reath fight started (2960)
- b6: Miror B Peon Ferma fight started (2961)
- b7: Hunter Doken fight started (2962)

## +0x1C129

- b3: Chaser Kai fight started (2950)
- b4: Roller Boy Pike fight started (2951)
- b5: Bandana Guy Geats fight started (2952)
- b6: Hunter Geare fight started (2953)
- b7: Bodybuilder Akmen fight started (2954)

## +0x1C12A

- b0: Teacher Glais fight start (2939)

## +0x1C12B

- b0: Cooltrainer Buna fight start (2931)
- b1: Lady Rima fight start (2932)
- b2: Fun Old Man Varl fight start (2933)
- b3: Athlete Emia fight start (2934)
- b4: Teacher Holen fight start (2935)
- b5: Guy Harl fight start (2936)
- b6: Lady Brin fight start (2937)
- b7: Cooltrainer Tock fight start (2938)

## +0x1C12E

- b0: Hunter Zalo fight start (2971)
- b1: Rider Sosh fight start (2972)
- b2: Hunter Meli fight start (2973)
- b3: Chaser Mela fight start (2974)
- b4: Cipher Peon Sema fight start (2975)
- b5: Miror B fight start (2976)
- b7: Hunter Hoks Defeated

## +0x1C12F

- b0: St. Performer Simes fight start (2963)
- b1: Chaser Maiz fight start (2964)
- b2: Hunter Valen fight start (2965)
- b3: Rider Twan fight start (2966)
- b4: Chaser Rehan fight start (2967)
- b5: Bandana Guy Noxy fight start (2968)
- b6: Roller Boy Evat fight start (2969)
- b7: Rider Derid fight start (2970)

## 0x1C131

- b0: Rider Riden fight start (3011)
- b1: Hunter Telia fight start (3012)
- b2: St. Performer Notrz fight start (3013)
- b3: Hunter Weeg fight start (3014)
- b4: Cipher Peon Kison fight start (3015)
- b5: Cipher Peon Berin fight start (3016)

## +0x1C132

- b0: Cipher Peon Silton fight start (3003)
- b1: Cipher Peon Kass fight start (3004)
- b2: Cipher Peon Skrub fight start (both times) (3005)
- b5: Rider Turo fight start (3008)
- b6: Hunter Drovic fight start (3009)
- b7: Rider Kimit fight start (3010)

## +0x1C133

- b4: Cipher Peon Kass starts talking to you (2725)
- b6: Fun Old Man Skof fight start (3001)
- b7: Cipher Peon Doven fight start (3002)

## +0x1C170

- b0: Read first email from Duking (3531)

## +0x1C171

- b4: Relic Forest cutscene done (3527)

## +0x1C176

- b2: Eagun and Cipher Peon Skrub cutscene done (3551)

## +0x1C17E

- b0: Mirakle B fight start (3585)
- b1: ? (3587)
- b3: Fun Old Man Skof defeated (3590)
- b4: End of Skof talking? (3591)