import { getData } from "./actions";
import { QuotationApp } from "@/components/quotation-app";
export const dynamic="force-dynamic";
export default async function Page(){const data=await getData();return <QuotationApp {...data}/>}
