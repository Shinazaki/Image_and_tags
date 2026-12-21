import { useEffect, useRef, useState, type ChangeEvent } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { getRequestErrorMessage } from "../../api/errors";
import { createPost } from "../../api/posts";
import { useAuth } from "../../auth/AuthContext";
import { invalidatePostsFeedCache } from "../../hooks/usePostsFeed";
import styles from "./CreatePostPage.module.css";

const ALLOWED_IMAGE_TYPES = [
  "image/jpeg",
  "image/png",
  "image/webp",
  "image/gif",
];
const MAX_IMAGE_SIZE = 10 * 1024 * 1024;
const MAX_TAGS = 20;
const MAX_TAG_LENGTH = 64;

const parseTags = (rawTags: string): string[] => {
  const tags = rawTags
    .split(",")
    .map((tag) => tag.trim().replace(/^#+/, "").toLowerCase())
    .filter(Boolean);

  return [...new Set(tags)];
};

const CreatePostPage = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [tagsInput, setTagsInput] = useState("");
  const [image, setImage] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);

  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  const fileInputRef = useRef<HTMLInputElement>(null);
  const previewUrlRef = useRef<string | null>(null);

  const tags = parseTags(tagsInput);

  const updatePreview = (file: File | null) => {
    if (previewUrlRef.current) {
      URL.revokeObjectURL(previewUrlRef.current);
    }

    const nextPreviewUrl = file ? URL.createObjectURL(file) : null;
    previewUrlRef.current = nextPreviewUrl;
    setPreviewUrl(nextPreviewUrl);
  };

  useEffect(() => {
    return () => {
      if (previewUrlRef.current) {
        URL.revokeObjectURL(previewUrlRef.current);
      }
    };
  }, []);

  const handleFileChange = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0] ?? null;
    setError(null);

    if (!file) {
      setImage(null);
      updatePreview(null);
      return;
    }

    if (!ALLOWED_IMAGE_TYPES.includes(file.type)) {
      setError("Поддерживаются только JPEG, PNG, WEBP и GIF");
      event.target.value = "";
      return;
    }

    if (file.size > MAX_IMAGE_SIZE) {
      setError("Размер изображения не должен превышать 10 МБ");
      event.target.value = "";
      return;
    }

    setImage(file);
    updatePreview(file);
  };

  const handleSubmit = async (e: any) => {
    e.preventDefault();
    setError(null);

    const trimmedName = name.trim();
    const trimmedDescription = description.trim();
    if (!image) {
      setError("Выберите изображение");
      return;
    }
    if (!trimmedName) {
      setError("Введите название");
      return;
    }

    if (trimmedName.length > 128) {
      setError("Название не должно быть длиннее 128 символов");
      return;
    }

    if (trimmedDescription.length > 512) {
      setError("Описание не должно быть длиннее 512 символов");
      return;
    }

    if (tags.length === 0) {
      setError("Добавьте хотя бы один тег");
      return;
    }

    if (tags.length > MAX_TAGS) {
      setError(`Можно добавить не больше ${MAX_TAGS} тегов`);
      return;
    }

    if (tags.some((tag) => tag.length > MAX_TAG_LENGTH)) {
      setError(`Каждый тег должен быть не длиннее ${MAX_TAG_LENGTH} символов`);
      return;
    }

    setIsLoading(true);

    try {
      await createPost({
        name: trimmedName,
        description: trimmedDescription || undefined,
        tags,
        image,
      });
      invalidatePostsFeedCache();
      navigate("/");
      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }
    } catch (err) {
      setError(getRequestErrorMessage(err));
    } finally {
      setIsLoading(false);
    }
  };

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  return (
    <div className={styles.create_post_page}>
      <div className={styles.wrapper}>
        <form className={styles.container} onSubmit={handleSubmit}>
          <h1>Новый пост</h1>

          <label className={styles.upload_area}>
            <input
              ref={fileInputRef}
              type="file"
              accept="image/jpeg,image/png,image/webp,image/gif"
              onChange={handleFileChange}
            />
            {previewUrl ? (
              <img src={previewUrl} alt="Предпросмотр изображения" />
            ) : (
              <span className={styles.upload_hint}>
                Нажмите, чтобы выбрать изображение
                <br />
                <small>JPEG, PNG, WEBP или GIF до 10 МБ</small>
              </span>
            )}
          </label>

          {image && <p className={styles.file_name}>{image.name}</p>}

          <label className={styles.field}>
            <span>Название</span>
            <input
              type="text"
              value={name}
              onChange={(event) => setName(event.target.value)}
              placeholder="Введите название"
              maxLength={128}
              required
            />
          </label>

          <label className={styles.field}>
            <span>Описание</span>
            <textarea
              value={description}
              onChange={(event) => setDescription(event.target.value)}
              placeholder="Введите описание"
              maxLength={512}
            />
          </label>

          <label className={styles.field}>
            <span>Теги</span>
            <input
              type="text"
              value={tagsInput}
              onChange={(event) => setTagsInput(event.target.value)}
              placeholder="Например: учеба, мемы"
            />
            <span className={styles.hint}>
              Через запятую, до {MAX_TAGS} тегов
            </span>
          </label>

          {tags.length > 0 && (
            <div className={styles.tag_list}>
              {tags.map((tag) => (
                <span key={tag} className={styles.tag}>
                  #{tag}
                </span>
              ))}
            </div>
          )}

          {error && <p className={styles.errorMessage}>{error}</p>}
          <button type="submit" disabled={isLoading}>
            {isLoading ? "Загрузка..." : "Добавить пост"}
          </button>
        </form>
      </div>
    </div>
  );
};

export default CreatePostPage;
