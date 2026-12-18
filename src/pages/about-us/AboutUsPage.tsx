import styles from "./AboutUsPage.module.css";
import {
  AuthorCard,
  AuthorCardData,
} from "../../components/common/author-card/AuthorCard";

const AboutUsPage = () => {
  const authors: AuthorCardData[] = [
    {
      name: "Дмитрий",
      description: "Разработал Backend часть, а также дизайн",
      image_url: "/images/backend_dev.jpg",
      role: "Backend, Design",
      quote: "Пупупу",
    },
    {
      name: "Михаил",
      description:
        "Занимался построением архитектуры приложения и разработкой Frontend части",
      image_url: "/images/team_lead.jpg",
      role: "Team Lead, Frontend",
      quote: "Если пьянка неизбежна, пить надо первым",
    },
    {
      name: "Полина",
      description:
        "Занималась тестированием через Swagger а также через библиотеку pytest",
      image_url: "/images/qalinka.jpg",
      role: "QA",
      quote: "Привет я полина",
    },
  ];
  return (
    <div className={styles.about_us_page}>
      <div className={styles.content_wrapper}>
        <h1 className={styles.pageTitle}>Наша команда</h1>
        <p className={styles.pageDescription}>
          В нашей команде работали самые профессиональные разработчики
        </p>
        <div className={styles.authorsGrid}>
          {authors.map((authorCard) => (
            <AuthorCard authorCard={authorCard} />
          ))}
        </div>
        <div className={styles.donationText}>
          <p>Вы можете поддержать нас:</p>
          <div className={styles.donationButtons}>
            <a
              href="https://nowpayments.io/donation?api_key=2a79c155-a17a-4857-8b38-4032612353d3"
              target="_blank"
              rel="noreferrer noopener"
            >
              <img
                src="https://nowpayments.io/images/embeds/donation-button-white.svg"
                alt="Cryptocurrency & Bitcoin donation button by NOWPayments"
              />
            </a>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AboutUsPage;
