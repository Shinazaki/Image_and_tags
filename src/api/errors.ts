import axios from "axios";

interface ValidationError {
  msg?: string;
}

export const getRequestErrorMessage = (error: unknown): string => {
  if (!axios.isAxiosError(error)) {
    return error instanceof Error ? error.message : "Неизвестная ошибка";
  }

  if (!error.response) {
    return "Не удалось подключиться к серверу";
  }

  const { status, data } = error.response;
  const detail: unknown = data?.detail;

  if (status === 401) {
    return "Требуется авторизация";
  }

  if (status === 403) {
    return "Недостаточно прав";
  }

  if (status === 404) {
    return "Не найдено";
  }

  if (typeof detail === "string") {
    return detail;
  }

  if (Array.isArray(detail)) {
    const messages = detail
      .map((item: ValidationError | null) => item?.msg)
      .filter((message): message is string => Boolean(message));

    if (messages.length > 0) {
      return messages.join("; ");
    }
  }

  return `Ошибка запроса (${status})`;
};
