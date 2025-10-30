import './globals.scss';
import type {Metadata} from 'next';

export const metadata: Metadata = {
  title: 'آزمایش حل شدن ذرات - انیمیشن آموزشی',
  description:
    'انیمیشن علمی درباره حل شدن ذرات با استفاده از ریموشن و نکست برای دانش آموزان مقطع ابتدایی تا راهنمایی.'
};

export default function RootLayout({children}: {children: React.ReactNode}) {
  return (
    <html lang="fa">
      <body>{children}</body>
    </html>
  );
}
