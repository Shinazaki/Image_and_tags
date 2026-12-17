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
      image_url: "/images/rook_question.png",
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
      image_url: "/images/rook_question.png",
      role: "QA",
      quote: "Привет я полина",
    },
  ];
  return (
    <div className={styles.about_us_page}>
      <div className={styles.content_wrapper}>
        <h1 className={styles.pageTitle}>Наша команда</h1>
        <p className={styles.pageDescription}>
          В нашей команде работали самые профессиональные разработчики с 5+
          годами разработки в продакшене
        </p>
        <div className={styles.authorsGrid}>
          {authors.map((authorCard) => (
            <AuthorCard authorCard={authorCard} />
          ))}
        </div>
      </div>
    </div>
  );
};

export default AboutUsPage;
