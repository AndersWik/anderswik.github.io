/*
 * The levels of Tux Shooter.
 *
 * name        shown at the top of the screen
 * scene       which background to draw: "ice", "ship" or "city"
 * enemies     the penguins to shoot: what they wear and hold
 * civilians   the penguins NOT to shoot
 * spots       where targets pop up: the top left of an 80 x 120 box. In a
 *             "door" the whole penguin shows, in a "window" only its top half.
 * targets     how many targets pop up during the level
 * interval    milliseconds between two targets
 *
 * A penguin is described by what it looks like. Everything can be left out.
 * Enemies glare and hold a weapon; civilians are scared, with their
 * flippers up in the air, so you can tell them apart at a glance:
 *   face      "angry" or "scared"
 *   hat       "beanie", "fedora", "tricorn", "bandana" or "bow"
 *   hatColor  the color of the hat
 *   scarf     the color of a scarf
 *   suit      true for a striped suit, with a tie in the color "tie"
 *   hold      "snowball", "sword", "pistol", "flintlock" (an old pirate gun)
 *             or "tommygun"
 *   eyepatch  true for an eyepatch
 */

// Everyday penguins, the same on every level: don't shoot them!
const CIVILIANS = [
    { face: "scared", scarf: "#4a8be0" },
    { face: "scared", hat: "bow", hatColor: "#ff6f9c" }
];

const LEVELS = [
    {
        name: "The iceberg",
        scene: "ice",
        enemies: [
            { face: "angry", hold: "snowball" },
            { face: "angry", hold: "snowball", hat: "beanie", hatColor: "#e53935" },
            { face: "angry", hold: "snowball", scarf: "#5fb34a" },
            { face: "angry", hold: "snowball", hat: "beanie", hatColor: "#3d7bd9", scarf: "#f2c500" }
        ],
        civilians: CIVILIANS,
        spots: [
            { x: 220, y: 120, place: "door" },
            { x: 480, y: 120, place: "door" },
            { x: 170, y: 250, place: "door" },
            { x: 500, y: 250, place: "door" },
            { x: 170, y: 400, place: "door" },
            { x: 520, y: 400, place: "door" }
        ],
        targets: 10,
        interval: 1000
    },
    {
        name: "The pirate ship",
        scene: "ship",
        enemies: [
            { face: "angry", hat: "tricorn", hold: "sword" },
            { face: "angry", hat: "tricorn", hold: "flintlock", eyepatch: true },
            { face: "angry", hat: "bandana", hatColor: "#d42020", hold: "sword", eyepatch: true },
            { face: "angry", hat: "bandana", hatColor: "#d42020", hold: "flintlock" }
        ],
        civilians: CIVILIANS,
        spots: [
            { x: 150, y: 155, place: "door" },
            { x: 360, y: 205, place: "door" },
            { x: 560, y: 180, place: "door" },
            { x: 175, y: 362, place: "window" },
            { x: 320, y: 362, place: "window" },
            { x: 455, y: 362, place: "window" }
        ],
        targets: 10,
        interval: 1000
    },
    {
        name: "Gangster town",
        scene: "city",
        enemies: [
            { face: "angry", hat: "fedora", hatColor: "#3a3a44", suit: true, tie: "#d42020", hold: "tommygun" },
            { face: "angry", hat: "fedora", hatColor: "#6b4a2b", suit: true, tie: "#f2c500", hold: "pistol" },
            { face: "angry", hat: "fedora", hatColor: "#2a2a30", suit: true, tie: "#4a8be0", hold: "tommygun" },
            { face: "angry", hat: "fedora", hatColor: "#5a5a66", suit: true, tie: "#d42020", hold: "pistol", eyepatch: true }
        ],
        civilians: CIVILIANS,
        spots: [
            { x: 170, y: 155, place: "window" },
            { x: 360, y: 155, place: "window" },
            { x: 560, y: 155, place: "window" },
            { x: 170, y: 305, place: "window" },
            { x: 360, y: 305, place: "window" },
            { x: 550, y: 305, place: "window" },
            { x: 170, y: 460, place: "door" },
            { x: 550, y: 460, place: "door" }
        ],
        targets: 10,
        interval: 1000
    }
];
