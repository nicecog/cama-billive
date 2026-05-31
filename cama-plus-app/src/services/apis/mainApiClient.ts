import axios, {
  AxiosInstance,
  AxiosInterceptorManager,
  AxiosRequestConfig,
  AxiosResponse,
  AxiosError,
} from 'axios';

import {
  currentStage,
  resolveAdminUrl,
  resolveApiBaseUrl,
} from '@/config/stage';
import { getTokenEncryptedStorage } from '@/storages/tokenStorage';

interface ResponseError {
  message: string;
  status: number;
}

interface CustomResponse<T = any> {
  error?: ResponseError;
  response?: T;
  success: boolean;
}

interface ICustomAxiosInstance extends AxiosInstance {
  interceptors: {
    request: AxiosInterceptorManager<AxiosRequestConfig>;
    response: AxiosInterceptorManager<AxiosResponse<CustomResponse>>;
  };
  getUri(config?: AxiosRequestConfig): string;
  request<T>(config: AxiosRequestConfig): Promise<T>;
  get<T>(url: string, config?: AxiosRequestConfig): Promise<T>;
  delete<T>(url: string, config?: AxiosRequestConfig): Promise<T>;
  head<T>(url: string, config?: AxiosRequestConfig): Promise<T>;
  options<T>(url: string, config?: AxiosRequestConfig): Promise<T>;
  post<T>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T>;
  put<T>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T>;
  patch<T>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T>;
}

export { currentStage } from '@/config/stage';

export const adminUrl = resolveAdminUrl(currentStage);

const mainApiClient: ICustomAxiosInstance = axios.create({
  baseURL: resolveApiBaseUrl(currentStage),
  timeout: 30000,
});

if (__DEV__) {
  // eslint-disable-next-line no-console
  console.log('[cama-api] stage=', currentStage, 'baseURL=', mainApiClient.defaults.baseURL);
}

mainApiClient.interceptors.request.use(async (request: AxiosRequestConfig) => {
  const token = await getTokenEncryptedStorage();
  if (token) {
    request.headers = { ['api_key']: `Bearer ${token}` };
  }
  return request;
});

mainApiClient.interceptors.response.use(
  res => {
    const { response, error } = res.data;

    if (error) {
      return Promise.reject(JSON.stringify(error, null, 2));
    } else {
      return response;
    }
  },
  (error: AxiosError<CustomResponse>) => {
    if (error?.response?.data?.error?.message) {
      return Promise.reject(error?.response?.data?.error?.message);
    }
    return Promise.reject(`Network Error. \n code: ${error?.response?.status}`);
  },
);

export default mainApiClient;
