// Worked example: the radio repair worker (22 parts). Copy to rig.js and replace the numbers.
// All coordinates are pixels in the full drawing, scaled so the character is about 2048 tall.
window.RIG={
 title:'Anime character in layers',
 label:'An anime radio repair worker with lavender hair, a red jacket and a radio backpack, shown as separate flat layers in 3D space. Drag to orbit, tap to nudge.',
 width:1360,                 // drawing width
 centre:[690,1040],          // middle of the body; eyes left and right of this x blink on their own lid line
 floor:2046,                 // where the drawing is cut off
 neck:[715,560],             // head pivot: bottom of the neck
 hips:1350,                  // widest sideways shift happens here
 closeup:[440,720,980],      // close-up: centre y, width shown, height shown
 lids:[[580.4,378.3,636.5,364.1],[738.2,344,801.4,340.2]],   // lower lid line of each eye: x,y,x2,y2
 loop:15,
 camera:{yaw:[[0,0],[2.2,0],[4.6,-1.2],[5.3,-1.2],[7.9,.85],[8.3,.85],[9.8,0],[15,0]],zoom:[[0,0],[10,0],[11.1,1],[13.4,1],[14.8,0],[15,0]]},
 // scripted face during the close-up: when it applies, where the eyes look (px), when she smiles
 acting:{window:[[0,0],[10.3,0],[10.7,1],[14,1],[14.4,0],[15,0]],gaze:[[0,0],[11.2,0],[11.34,-10],[11.75,-10],[11.9,10],[12.3,10],[12.42,0],[15,0]],smile:[[0,0],[12.4,0],[12.54,1],[14.45,1],[14.6,0],[15,0]]},
 poses:[[.5,-.07],[2,.085],[8.8,-.08],[10,.085],[11.45,-.085],[13.5,.075],[14.7,0]],
 // [speed rad/s, damping]. head, lock and ahoge were fitted to a real reel; the rest were set by eye
 springs:{head:[5.1,.53],lock:[7.1,.12],tip:[8.5,.16],bangs:[13,.3],ahoge:[10.6,.2],back:[5.4,.24],ant:[12,.1],cable:[6.5,.09],arm:[6.2,.28],bob:[10,.3]},
 parts:[
 {id:'hairBack',box:[76, 82, 1306, 1454],z:-190,head:1,hang:[690,430,900,1.5],lag:['back',.55]},
 {id:'pack',box:[210, 68, 510, 1116],z:-120,ant:[600,520],breathe:1},
 {id:'armR',box:[914, 790, 1308, 1990],z:-55,arm:[980,760]},
 {id:'armL',box:[34, 666, 468, 1992],z:-45,arm:[400,760]},
 {id:'lining',box:[470, 540, 946, 1566],z:-25,breathe:1,hem:[1000,620]},
 {id:'neck',box:[658, 422, 786, 602],z:-8,breathe:1,rigid:580},
 {id:'torso',box:[212, 556, 1086, 2048],z:0,breathe:1,chest:1},
 {id:'cable',box:[786, 1378, 924, 1816],z:22,swing:[822,1390]},
 {id:'loop',box:[802, 1282, 840, 1408],z:30,breathe:1},
 {id:'jackR',box:[830, 574, 1130, 1620],z:50,breathe:1,hem:[1000,620]},
 {id:'jackL',box:[278, 550, 656, 1640],z:60,breathe:1,hem:[1000,620]},
 {id:'ahoge',box:[522, 6, 702, 164],z:135,head:1,hang:[692,108,-100,.9],lag:['ahoge',2.4]},
 {id:'face',box:[524, 138, 882, 532],z:42,head:1,bend:[703,181]},
 {id:'whites',box:[566, 318, 820, 382],z:43,eye:1,head:1,bend:[703,181]},
 {id:'irises',box:[592, 306, 794, 378],z:44,eye:1,gaze:1,head:1,bend:[703,181]},
 {id:'lashes',box:[540, 296, 850, 392],z:45,eye:1,head:1,bend:[703,181]},
 {id:'lids',box:[540, 296, 850, 392],z:45.5,lids:1,head:1,bend:[703,181]},
 {id:'mouth',box:[678, 422, 746, 466],z:43.5,smile:0,head:1,bend:[703,181]},
 {id:'smile',box:[678, 422, 746, 466],z:43.6,smile:1,head:1,bend:[703,181]},
 {id:'lockR',box:[784, 318, 962, 1110],z:112,head:1,hang:[830,440,660,1.7],lag:['lock',.5],whip:.5},
 {id:'lockL',box:[450, 348, 638, 1116],z:124,head:1,hang:[575,440,670,1.7],lag:['lock',.5],whip:.5},
 {id:'bangs',box:[380, 62, 974, 490],z:155,head:1,hang:[690,150,370,.5],lag:['bangs',.35]},
 ]};
