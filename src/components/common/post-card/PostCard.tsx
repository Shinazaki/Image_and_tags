import { useState } from "react";
import { Link } from "react-router-dom";
import type { Post } from "../../../api/posts";
import styles from "./PostCard.module.css";

interface PostCardProps {
  post: Post;
}

export const PostCard = ({ post }: PostCardProps) => {
  const [imageFailed, setImageFailed] = useState(false);
  const showImage = Boolean(post.image_url) && !imageFailed;

  return (
    <Link to={`/post/${post.id}`} className={styles.card_link}>
      <article className={styles.post_card}>
        <div className={styles.image_placeholder}>
          {showImage && (
            <img
              src={post.image_url}
              alt={post.name}
              loading="lazy"
              onError={() => setImageFailed(true)}
            />
          )}
        </div>
      </article>
    </Link>
  );
};
