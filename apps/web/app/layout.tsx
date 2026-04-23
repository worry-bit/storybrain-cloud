import "./globals.css";

export const metadata = {
  title: "StoryBrain Cloud",
  description: "Kid-safe story retrieval and controlled narration demo"
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="zh-CN">
      <body>{children}</body>
    </html>
  );
}
