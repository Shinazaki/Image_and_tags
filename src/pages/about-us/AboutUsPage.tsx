import React from "react";
import styles from "./AboutUsPage.module.css";

const AboutUsPage = () => {
  return (
    <div className={styles.login_page}>
      <div className={styles.wrapper}>
        <h1>О нашей команде</h1>
        <div className={styles.authorsGrid}></div>
      </div>
    </div>
  );
};

export default AboutUsPage;
