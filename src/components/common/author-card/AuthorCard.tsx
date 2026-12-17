import styles from "./PostCard.module.css";

interface AuthorCardData {
  name: string;
  description: string;
  image_url: string;
  role: string;
  quote: string;
}

interface AuthorCardProps {
  authorCard: AuthorCardData;
}

export const PostCard = ({ authorCard }: AuthorCardProps) => {
  const { name, description, image_url, role, quote } = authorCard;

  return (
    <article className={styles.post_card}>
      <div className={styles.image_placeholder}>
        <img
          src={image_url || "/images/rock_question.png"}
          alt={name}
          loading="lazy"
          onError={(e) => {
            e.currentTarget.src = "/images/rock_question.png";
          }}
        />
      </div>

      <div className={styles.content}>
        <h2 className={styles.name}>{name}</h2>
        <span className={styles.role}>{role}</span>
        <p className={styles.description}>{description}</p>

        <blockquote className={styles.quote}>
          <p>{quote}</p>
        </blockquote>
      </div>
    </article>
  );
};
