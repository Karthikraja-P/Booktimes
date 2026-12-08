import type { Book } from "../../types";

const storyDetails = [
    {
        id: "aaravs-rainbow-sunday",
        title: "Aarav’s Rainbow Sunday",
        description: "Aarav and Bruno set out on a family picnic filled with colour, laughter, and a rainbow surprise.",
        age: "4–8",
        color: "yellow",
    },
    {
        id: "raindrop-rocket",
        title: "Raindrop Rocket and the Secret Garden Stream",
        description: "Anaya and Bubu launch a tiny leaf-and-twig rocket down a rainy garden stream.",
        age: "4–8",
        color: "blue",
    },
    {
        id: "breezebuilders-science-show",
        title: "The Breezebuilders' Big Science Show",
        description: "Nila and her friends build a miniature town and test how wind can power it for their school science show.",
        age: "6–10",
        color: "mint",
    },
    {
        id: "cake-that-carried-a-thousand-hugs",
        title: "The Cake That Carried a Thousand Hugs",
        description: "Aarav and Momo help plan a birthday surprise for Grandma, one secret recipe at a time.",
        age: "4–8",
        color: "pink",
    },
    {
        id: "day-our-school-turned-into-a-story",
        title: "The Day Our School Turned Into a Story",
        description: "Handmade books, puppet stages, and painted corridors turn a school festival into a story everyone can join.",
        age: "5–9",
        color: "peach",
    },
    {
        id: "little-flag-that-found-its-way-home",
        title: "The Little Flag That Found Its Way Home",
        description: "A playful gust carries a handmade tricolour across town, bringing Aarohi and her neighbours together.",
        age: "5–9",
        color: "peach",
    },
    {
        id: "great-little-wheel-race",
        title: "The Great Little Wheel Race",
        description: "Five friends ride a bicycle race and discover what it means to cross the finish line together.",
        age: "5–9",
        color: "yellow",
    },
    {
        id: "holiday-match-that-made-room-for-everyone",
        title: "The Holiday Match That Made Room for Everyone",
        description: "Friends make new rules for a holiday cricket match so younger players and beginners can join in.",
        age: "5–9",
        color: "mint",
    },
    {
        id: "little-bridge-of-big-hearts",
        title: "The Little Bridge of Big Hearts",
        description: "Aarav, his friends, and their puppy Biscuit build a garden bridge everyone can use.",
        age: "4–8",
        color: "pink",
    },
    {
        id: "day-the-zoo-taught-us-to-listen",
        title: "The Day the Zoo Taught Us to Listen",
        description: "Young explorers slow down at the zoo and discover the sounds they had been walking past.",
        age: "4–8",
        color: "blue",
    },
    {
        title: "The Map That Changed When We Helped",
        id: "map-that-changed-when-we-helped",
        description: "At the Little Wonders Festival, Nila discovers a map that reveals new paths each time her friends lend a hand.",
        age: "5–9",
        color: "yellow",
    },
    {
        title: "The Map of Mum's Little Joys",
        id: "map-of-mums-little-joys",
        description: "A child makes Mum a treasure map of her favourite little moments, from spiced tea to porch blossoms.",
        age: "4–8",
        color: "pink",
    },
    {
        title: "The Little Seed That Brought Us Together",
        id: "little-seed-that-brought-us-together",
        description: "Aarav, his friends, and a playful puppy plant a seed and learn how patience and teamwork help it grow.",
        age: "4–8",
        color: "mint",
    },
    {
        title: "The Little Trip That Took the Long Way",
        id: "little-trip-that-took-the-long-way",
        description: "A family follows unexpected detours and discovers how a longer journey can make room for memorable moments.",
        age: "4–8",
        color: "blue",
    },
    {
        title: "The Little Paws That Found a Safe Home",
        id: "little-paws-that-found-a-safe-home",
        description: "Friends hear a whimper in a quiet lane and help a lost puppy find a safe, loving home.",
        age: "4–8",
        color: "peach",
    },
];

export const customizedStories: Book[] = storyDetails.map(story => ({
    ...story,
    ta: "",
    collection: "customized-stories",
    symbol: "",
    languages: ["en"],
    available: false,
}));

export function customizedStoryPreviewSlug(bookId: string) {
    return storyDetails.find(story => story.id === bookId)?.id;
}
