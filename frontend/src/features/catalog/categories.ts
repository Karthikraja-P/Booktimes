import type { Book, Collection } from "../../types";

const catalogueGroups = [
    { id: "kids", title: "Kids" },
    { id: "alphabet", title: "Early Learning", parentId: "kids" },
    { id: "customized-stories", title: "Customized Stories", parentId: "kids" },
    { id: "medical", title: "Medical" },
    { id: "engineering", title: "Engineering" },
    { id: "competitive-exams", title: "Competitive Exams" },
];

export const categories: Collection[] = catalogueGroups.map(group => ({
    ...group,
    ta: "",
    symbol: "",
    color: "peach",
}));

export function bookMatchesCategory(book: Book, categoryId: string) {
    return book.collection === categoryId ||
        categories.some(category => category.id === book.collection && category.parentId === categoryId);
}

export function categoryLabel(category: Collection) {
    const parent = categories.find(item => item.id === category.parentId);
    return parent ? `${parent.title} → ${category.title}` : category.title;
}
