import { Link } from 'react-router-dom'
import styles from './NotFoundPage.module.css'

export default function NotFoundPage() {
  return (
    <section className={styles.notFound}>
      <h1 className={styles.title}>404</h1>
      <p className={styles.description}>Страница не найдена</p>
      <Link to="/" className={styles.backLink}>
        Вернуться на главную
      </Link>
    </section>
  )
}
