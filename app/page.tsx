import styles from './page.module.scss';

export default function HomePage() {
  return (
    <main className="main-wrapper">
      <section className="hero-card">
        <h1 className={styles.title}>آزمایش حل شدن ذرات</h1>
        <p className={styles.subtitle}>
          این انیمیشن به شما نشان می‌دهد که چرا ذرات ریزتر در آب سریع‌تر حل می‌شوند. هر صحنه با رنگ‌های شاد و شخصیت‌های
          کارتونی طراحی شده تا مفهوم علمی را جذاب‌تر کند.
        </p>
        <div className="cta-buttons">
          <a href="/api/video" className="primary" download>
            دانلود ویدئو MP4 نهایی
          </a>
          <a
            href="https://www.remotion.dev/docs"
            className="secondary"
            target="_blank"
            rel="noreferrer"
          >
            درباره Remotion بیشتر بدانید
          </a>
        </div>
      </section>

      <section className="video-preview">
        <h2>پیش نمایش تعاملی</h2>
        <video
          className={styles.videoPlayer}
          src="/video/dissolution.mp4"
          controls
          autoPlay
          muted
          playsInline
          loop
          poster="/thumbnails/dissolution-cover.png"
          style={{width: '100%', borderRadius: '18px', boxShadow: '0 12px 30px rgba(0,0,0,0.12)'}}
        >
          مرورگر شما از نمایش ویدئو پشتیبانی نمی‌کند.
        </video>
      </section>

      <p className="note">
        توجه: نسخه MP4 این انیمیشن با نرخ ۲۴ فریم بر ثانیه و رزولوشن ۱۰۸۰p تولید شده و شامل موسیقی پس‌زمینه و افکت‌های صوتی
        آموزشی است. برای تولید مجدد ویدئو، از اسکریپت <code>npm run render:video</code> استفاده کنید.
      </p>
    </main>
  );
}
