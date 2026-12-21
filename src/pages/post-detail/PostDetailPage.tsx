import {Link, useNavigate, useParams} from "react-router-dom";
import {type FormEvent, useEffect, useState} from "react";
import {usePost} from "../../hooks/usePost";
import {useAuth} from "../../auth/AuthContext";
import {getRequestErrorMessage} from "../../api/errors";
import {deletePost, getRandomPosts, type Post} from "../../api/posts";
import {setTagBan} from "../../api/tags";
import styles from "./PostDetailPage.module.css";
import {CurrentUser} from "../../api/auth.ts";
import {getCurrentUser} from "../../api/profile.ts";
import {invalidatePostsFeedCache} from "../../hooks/usePostsFeed";
import {useBackToFeed} from "../../hooks/useBackToFeed";
import NotFoundPage from "../not-found/NotFoundPage";

const SIDEBAR_CARD_COUNT = 8;
const DEFAULT_AVATAR = "/images/rook_left.png";

const formatDate = (value: string): string =>
  new Intl.DateTimeFormat("ru-RU", {
    day: "numeric",
    month: "long",
    year: "numeric",
  }).format(new Date(value));

const StateView = ({text, error, onRetry}: { text?: string; error?: string; onRetry?: () => void }) => (
  <div className={styles.post_page}>
    <div className={styles.content_wrapper}>
      <div className={styles.state_card}>
        <p className={error ? styles.error : styles.state_text}>{error ?? text}</p>
        {onRetry && (
          <button type="button" className={styles.retry_button} onClick={onRetry}>
            Повторить
          </button>
        )}
      </div>
    </div>
  </div>
);

export const PostDetailPage = () => {
  const {id} = useParams();
  const postId = Number(id);
  const navigate = useNavigate();
  const backToFeed = useBackToFeed();
  const {user} = useAuth();

  const {post, isLoading, isNotFound, error, retry} = usePost(postId);

  const [currentUser, setCurrentUser] = useState<CurrentUser | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const [isDeleting, setIsDeleting] = useState(false);
  const [banningTagId, setBanningTagId] = useState<number | null>(null);
  const [randomPosts, setRandomPosts] = useState<Post[]>([]);
  const [isRandomLoading, setIsRandomLoading] = useState(true);

  useEffect(() => {
    const controller = new AbortController();
    setIsRandomLoading(true);

    getRandomPosts({limit: SIDEBAR_CARD_COUNT + 1, signal: controller.signal})
      .then((data) => {
        if (!controller.signal.aborted) {
          setRandomPosts(data.filter((item) => item.id !== postId).slice(0, SIDEBAR_CARD_COUNT));
        }
      })
      .catch(() => {
        if (!controller.signal.aborted) setRandomPosts([]);
      })
      .finally(() => {
        if (!controller.signal.aborted) setIsRandomLoading(false);
      });

    return () => controller.abort();
  }, [postId]);

  useEffect(() => {
    if (!user) {
      setCurrentUser(null);
      return;
    }

    let cancelled = false;
    getCurrentUser()
      .then((me) => !cancelled && setCurrentUser(me))
      .catch(() => !cancelled && setCurrentUser(null));

    return () => {
      cancelled = true;
    };
  }, [user]);

  useEffect(() => setActionError(null), [postId]);

  if (isLoading) return <StateView text="Загрузка..."/>;
  if (error) return <StateView error={error} onRetry={retry}/>;
  if (isNotFound || !post) return <NotFoundPage/>;

  const isAdmin = currentUser?.role === "admin";
  const canDeletePost = isAdmin || currentUser?.id === post.author.id;
  const visibleTags = post.tags ?? [];

  const handleDeletePost = async () => {
    if (!canDeletePost || isDeleting) return;
    if (!window.confirm(`Удалить пост «${post.name}»?`)) return;

    setIsDeleting(true);
    setActionError(null);

    try {
      await deletePost(post.id);
      invalidatePostsFeedCache();
      navigate("/", {replace: true});
    } catch (err) {
      setActionError(getRequestErrorMessage(err));
    } finally {
      setIsDeleting(false);
    }
  };

  const handleBanTag = async (tagId: number, tagName: string) => {
    if (!isAdmin || banningTagId !== null) return;
    if (!window.confirm(`Забанить тег #${tagName}?`)) return;

    setBanningTagId(tagId);
    setActionError(null);

    try {
      await setTagBan(tagId, true);
    } catch (err) {
      setActionError(getRequestErrorMessage(err));
    } finally {
      setBanningTagId(null);
    }
  };

  return (
    <div className={styles.post_page}>
      <div className={styles.content_wrapper}>
        <Link
          to="/"
          className={styles.back_link}
          onClick={(event) => {
            event.preventDefault();
            backToFeed();
          }}
        >
          <span aria-hidden="true">←</span> Назад к ленте
        </Link>

        <div className={styles.layout}>
          <article className={styles.post}>
            <div className={styles.image_wrap}>
              <img src={post.image_url} alt={post.name}/>
            </div>

            <div className={styles.info}>
              <div className={styles.author}>
                <Link to={`/user/${post.author.username}`} className={styles.authorLink}>
                  <img
                    className={styles.author_avatar}
                    src={post.author.avatar_url?.trim() || DEFAULT_AVATAR}
                    alt="avatar"
                    onError={(e) => {
                      if (!e.currentTarget.src.endsWith(DEFAULT_AVATAR)) {
                        e.currentTarget.src = DEFAULT_AVATAR;
                      }
                    }}
                  />
                  <div className={styles.authorInfo}>
                    <span className={styles.authorUsername}>@{post.author.username}</span>
                    <span className={styles.authorName}>
                      {post.author.name} {post.author.surname}
                    </span>
                  </div>
                </Link>
                <span className={styles.date}>{formatDate(post.created_at)}</span>
              </div>

              <h1 className={styles.title}>{post.name}</h1>
              {post.description && <p className={styles.description}>{post.description}</p>}

              {visibleTags.length > 0 && (
                <div className={styles.tags}>
                  {visibleTags.map((tag) => (
                    <Link to={"/?q=" + tag.name}>
                      <span key={tag.id} className={styles.tag}>
                      #{tag.name}
                        {isAdmin && (
                          <button
                            type="button"
                            className={styles.ban_button}
                            title={`Забанить тег #${tag.name}`}
                            aria-label={`Забанить тег #${tag.name}`}
                            disabled={banningTagId !== null}
                            onClick={() => void handleBanTag(tag.id, tag.name)}
                          >
                            ×
                          </button>
                        )}
                    </span>
                    </Link>

                  ))}
                </div>
              )}

              {actionError && <p className={styles.error}>{actionError}</p>}

              {canDeletePost && (
                <div className={styles.actions}>
                  <button
                    type="button"
                    className={styles.delete_button}
                    disabled={isDeleting}
                    onClick={() => void handleDeletePost()}
                  >
                    {isDeleting ? "Удаление..." : "Удалить пост"}
                  </button>
                </div>
              )}
            </div>
          </article>

          <aside className={styles.sidebar}>
            <div className={styles.sidebar_grid}>
              {isRandomLoading || randomPosts.length === 0
                ? Array.from({length: SIDEBAR_CARD_COUNT}, (_, i) => (
                  <div key={i} className={styles.mini_card}>
                    <div className={styles.mini_image}/>
                  </div>
                ))
                : randomPosts.map((item) => (
                  <Link key={item.id} to={`/post/${item.id}`} className={styles.mini_card}>
                    <img
                      className={styles.mini_image}
                      src={item.image_url}
                      alt={item.name}
                      loading="lazy"
                    />
                  </Link>
                ))}
            </div>
          </aside>
        </div>
      </div>
    </div>
  );
};