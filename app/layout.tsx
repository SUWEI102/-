import type { Metadata, Viewport } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";
const sans=Geist({subsets:["latin"],variable:"--font-geist"}); const mono=Geist_Mono({subsets:["latin"],variable:"--font-geist-mono"});
export const metadata:Metadata={title:"速维报价管理系统",description:"电脑产品与客户报价一体化管理"};
export const viewport:Viewport={themeColor:"#f5f7fa",width:"device-width",initialScale:1};
export default function RootLayout({children}:{children:React.ReactNode}){return <html lang="zh-CN" className="bg-background"><body className={`${sans.variable} ${mono.variable} font-sans`}>{children}</body></html>}
