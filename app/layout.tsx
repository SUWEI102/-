import type { Metadata, Viewport } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";
const sans=Geist({subsets:["latin"],variable:"--font-geist"}); const mono=Geist_Mono({subsets:["latin"],variable:"--font-geist-mono"});
export const metadata:Metadata={title:"速维回收报价台",description:"内存、硬盘与显卡回收价格管理和下家报价生成工具"};
export const viewport:Viewport={themeColor:"#f5f7fa",width:"device-width",initialScale:1};
export default function RootLayout({children}:{children:React.ReactNode}){return <html lang="zh-CN" className="bg-background"><body className={`${sans.variable} ${mono.variable} font-sans`}>{children}</body></html>}
