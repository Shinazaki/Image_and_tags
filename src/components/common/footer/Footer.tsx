import styles from "./Footer.module.css";
import { Link } from "react-router-dom";

export const Footer = () => {
  return (
    <footer className={styles.footer}>
      <Link
        to="/about_us"
        className={styles.about_us_link}
        aria-label="На главную"
      >
        <h1>О нас</h1>
      </Link>
    </footer>
  );
};
