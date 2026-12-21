import { useEffect, useState, type ChangeEvent } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router-dom";
import type { CurrentUser } from "../../api/auth";
import { getRequestErrorMessage } from "../../api/errors";
import type { PostsSort } from "../../api/posts";
import { deleteUserByAdmin, getCurrentUser } from "../../api/profile";
import { useAuth } from "../../auth/AuthContext";
import { PostCard } from "../../components/common/post-card/PostCard";
import { invalidatePostsFeedCache } from "../../hooks/usePostsFeed";
import { useBackToFeed } from "../../hooks/useBackToFeed";
import { useUserPosts } from "../../hooks/useUserPosts";
import NotFoundPage from "../not-found/NotFoundPage";
import styles from "./UserPostsPage.module.css";

const SKELETON_COUNT = 9;
const DEFAULT_AVATAR = "/images/rook_left.png";

export const UserPostsPage = () => {
  const { username = "" } = useParams();
  const navigate = useNavigate();
  const backToFeed = useBackToFeed();
  const [searchParams, setSearchParams] = useSearchParams();
  const { user } = useAuth();
  const [currentUser, setCurrentUser] = useState<CurrentUser | null>(null);
  const [isDeletingUser, setIsDeletingUser] = useState(false);
  const [actionError, setActionError] = useState<string | null>(null);

  const sort: PostsSort = searchParams.get("sort") === "old" ? "old" : "new";
  const {
    profile,
    posts,
    total,
    isLoading,
    isNotFound,
    error,
    hasMore,
    loadMore,
    retry,
  } = useUserPosts(username, sort);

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

  useEffect(() => setActionError(null), [username]);

  const handleSortChange = (event: ChangeEvent<HTMLSelectElement>) => {
    const nextSort: PostsSort = event.target.value === "old" ? "old" : "new";
    const nextParams = new URLSearchParams(searchParams);

    if (nextSort === "old") {
      nextParams.set("sort", "old");
    } else {
      nextParams.delete("sort");
    }

    setSearchParams(nextParams);
  };

  if (isNotFound) {
    return <NotFoundPage />;
  }

  const isInitialLoading = isLoading && posts.length === 0;
  const isEmpty = !isLoading && !error && posts.length === 0;
  const showLoadMore = hasMore && !error && posts.length > 0;
  const isOwnProfile = Boolean(user && profile && user.username === profile.username);
  const canDeleteUser = Boolean(
    currentUser?.role === "admin" && profile && currentUser.id !== profile.id,
  );

  const handleDeleteUser = async () => {
    if (!canDeleteUser || !profile || isDeletingUser) return;
    if (!window.confirm(`Удалить пользователя @${profile.username} и все его посты?`)) return;

    setIsDeletingUser(true);
    setActionError(null);

    try {
      await deleteUserByAdmin(profile.id);
      invalidatePostsFeedCache();
      navigate("/", { replace: true });
    } catch (err) {
      setActionError(getRequestErrorMessage(err));
    } finally {
      setIsDeletingUser(false);
    }
  };

  return (
    <div className={styles.user_posts_page}>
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

        {profile ? (
          <header className={styles.profile_header}>
            <img
              className={styles.avatar}
              src={profile.avatar_url?.trim() || DEFAULT_AVATAR}
              alt={`Аватар @${profile.username}`}
              onError={(e) => {
                if (!e.currentTarget.src.endsWith(DEFAULT_AVATAR)) {
                  e.currentTarget.src = DEFAULT_AVATAR;
                }
              }}
            />
            <div className={styles.profile_meta}>
              <h1 className={styles.username}>@{profile.username}</h1>
              <p className={styles.full_name}>
                {profile.name} {profile.surname}
              </p>
              <p className={styles.posts_count}>Постов: {total}</p>
            </div>
            {canDeleteUser && (
              <button
                type="button"
                className={styles.delete_user_button}
                disabled={isDeletingUser}
                onClick={() => void handleDeleteUser()}
              >
                {isDeletingUser ? "Удаление..." : "Удалить пользователя"}
              </button>
            )}
          </header>
        ) : (
          <div className={styles.profile_skeleton} />
        )}

        {actionError && <p className={styles.action_error}>{actionError}</p>}

        <div className={styles.controls_bar}>
          {isOwnProfile && (
            <button
              type="button"
              className={styles.post_button}
              onClick={() => navigate("/create_post")}
            >
              <span>Добавить пост</span>
            </button>
          )}
          <label className={styles.sort_control}>
            <span>Сортировка:</span>
            <select value={sort} onChange={handleSortChange}>
              <option value="new">Сначала новые</option>
              <option value="old">Сначала старые</option>
            </select>
          </label>
        </div>

        <div className={styles.posts_grid}>
          {isInitialLoading
            ? Array.from({ length: SKELETON_COUNT }, (_, index) => (
                <div key={index} className={styles.skeleton_card} />
              ))
            : posts.map((post) => <PostCard key={post.id} post={post} />)}
        </div>

        {showLoadMore && (
          <div className={styles.load_more_wrap}>
            <button
              type="button"
              className={styles.load_more_button}
              onClick={loadMore}
              disabled={isLoading}
            >
              {isLoading ? "Загрузка..." : "Показать ещё"}
            </button>
          </div>
        )}

        {error && (
          <div className={styles.state_block}>
            <p>{error}</p>
            <button
              type="button"
              className={styles.retry_button}
              onClick={retry}
              disabled={isLoading}
            >
              Повторить
            </button>
          </div>
        )}

        {isEmpty && (
          <p className={styles.state_block}>У пользователя пока нет постов</p>
        )}

        {!hasMore && posts.length > 0 && (
          <p className={styles.end_message}>Постов больше нет</p>
        )}
      </div>
    </div>
  );
};
