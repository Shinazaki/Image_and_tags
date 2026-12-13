import React from "react";
import styles from "./NotFoundPage.module.css";

const NotFoundPage = () => {
  return (
    <div className={styles.page}>
      <img src="/images/rook_question.png" alt="Страница не найдена" />
      <h1 className={styles.title}>404</h1>
      <h1 className={styles.subtitle}>Грач ничего не нашел</h1>
    </div>
  );
};

export default NotFoundPage;
