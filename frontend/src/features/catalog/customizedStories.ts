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
