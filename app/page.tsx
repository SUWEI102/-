import { getRecycleData } from "./recycle-actions";
import { RecycleApp } from "@/components/recycle-app";
export const dynamic="force-dynamic";
export default async function Page(){const data=await getRecycleData();return <RecycleApp {...data}/>}
