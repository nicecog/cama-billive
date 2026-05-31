import { Platform } from 'react-native';

/**
 * API / Admin WebView 스테이지.
 *
 * LOCAL — cama-plus-server (local-gabia, port 8080)
 * DEV     — dev-api.camaplus.me
 * PROD    — api.camaplus.me
 *
 * 로컬 테스트: 'LOCAL' 로 설정 후 scripts/run-local-stack.ps1 참고
 */
export type Stage = 'LOCAL' | 'DEV' | 'PROD';

/** 로컬 개발 시 'LOCAL', AWS 운영 연동 시 'PROD' */
export const currentStage: Stage = 'LOCAL';

const localApiHost =
  Platform.OS === 'android' ? 'http://10.0.2.2:8080/' : 'http://localhost:8080/';

/** 실기기(USB) 테스트 시 PC IP 로 교체 (예: http://192.168.0.10:8080/) */
export const localApiBaseUrlOverride: string | null = null;

export function resolveApiBaseUrl(stage: Stage): string {
  if (stage === 'LOCAL') {
    return localApiBaseUrlOverride ?? localApiHost;
  }
  if (stage === 'DEV') {
    return 'https://dev-api.camaplus.me/';
  }
  return 'https://api.camaplus.me/';
}

export function resolveAdminUrl(stage: Stage): string {
  if (stage === 'LOCAL') {
    // WebView(코칭/치료)는 로컬에 admin SPA 없으면 PROD CDN 사용
    return 'https://d3r7myc2vsc0rw.cloudfront.net';
  }
  if (stage === 'DEV') {
    return 'http://cama-admin.s3-website.ap-northeast-2.amazonaws.com';
  }
  return 'https://d3r7myc2vsc0rw.cloudfront.net';
}
