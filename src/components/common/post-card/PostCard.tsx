import { useState } from "react";
import type { Post } from "../../../api/posts";
import styles from "./PostCard.module.css";

interface PostCardProps {
  post: Post;
}

export const PostCard = ({ post }: PostCardProps) => {
  const [imageFailed, setImageFailed] = useState(false);
  const showImage = Boolean(post.image_url) && !imageFailed;

  return (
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
      <div className={styles.post_subtitles}>
        <p className={styles.post_name}>{post.name}</p>
        <p className={styles.post_author}>{post.author.username}</p>
      </div>
    </article>
  );
};
