export type Book = {
  id: string; version: number; title: string; ta: string; description: string; collection: string; age: string;
  color: "peach" | "mint" | "yellow" | "lavender" | "pink" | "blue"; symbol: string;
  languages: ("en" | "ta")[]; styles: ("semi-realistic" | "photorealistic")[];
  active: boolean; available: boolean; prices: Record<string, number>; shipping_minor: number; template_id: string | null; cover_asset_id?:string|null;
};
export type Template = {id:string; book_id:string; label:string; trim_width_mm:number; trim_height_mm:number; bleed_mm:number; pages:{number:number;asset_id:string;masks:Record<string,string>}[]};
export type Order = {identity_id:string;child_name?:string;language?:string;dedication?:string;id:string;title:string;draft_id:string;state:string;format:string;payment_state:string;total_minor:number;revision:number;pages:Record<string,string>;template_id:string;preview_pdf_id:string|null;final_pdf_id:string|null;minimum_dpi?:number;customer_approved_revision:number|null;admin_approved_revision:number|null;buyer:Record<string,string>;correction?:string;shipping_status?:string;awb?:string;shipment_id?:string};
export type Job = {id:string;draft_id:string;state:string;error:string|null;correction?:string};
export type Overview = {books:Book[];templates:Template[];orders:Order[];jobs:Job[];audit:{id:string;action:string;entity_id:string;created_at:number;actor:string}[];providers:{phonepe:boolean;phonepe_environment:string;shiprocket:boolean}};
export type AdminApi = <T=unknown>(path:string,init?:RequestInit)=>Promise<T>;
export type RunAction = (action:()=>Promise<unknown>)=>Promise<void>;
export const money=(value:number)=>new Intl.NumberFormat("en-IN",{style:"currency",currency:"INR"}).format(value/100);
