export type Book = {
    prices?: Record<string,number>;
    languages?: ("en" | "ta")[];
    styles?: string[];
    cover_asset_id?: string | null;
    id: string;
    title: string;
    ta: string;
    collection: string;
    age: string;
    color: string;
    symbol: string;
    description: string;
    available: boolean;
};
export type Collection = {
    parentId?: string;
    id: string;
    title: string;
    ta: string;
    symbol: string;
    color: string;
};
export type Draft = {
    language: "en" | "ta";
    id: string;
    book_id: string;
    name: string;
    state: string;
    identity_id: string | null;
};
export type Job = {
    id: string;
    draft_id: string;
    state: string;
    output_id: string | null;
    error: string | null;
};
