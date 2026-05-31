import mainApiClient from '@/services/apis/mainApiClient';

import {
  PatientAvailabilityDto,
  PatientFindLoginIdDto,
  PatientFindPasswordDto,
  PatientRegisterDto,
} from '@/services/apis/patientAuth/request';
import {
  PatientAvailabilityResp,
  PatientFindLoginIdResp,
  PatientFindPasswordResp,
} from '@/services/apis/patientAuth/response';

const patientAuthApi = {
  checkLoginId(dto: PatientAvailabilityDto) {
    return mainApiClient.post<PatientAvailabilityResp>(
      '/api/account/patient/check/login-id',
      dto,
    );
  },
  checkEmail(dto: PatientAvailabilityDto) {
    return mainApiClient.post<PatientAvailabilityResp>(
      '/api/account/patient/check/email',
      dto,
    );
  },
  checkPhone(dto: PatientAvailabilityDto) {
    return mainApiClient.post<PatientAvailabilityResp>(
      '/api/account/patient/check/phone',
      dto,
    );
  },
  checkPatientNumber(dto: PatientAvailabilityDto) {
    return mainApiClient.post<PatientAvailabilityResp>(
      '/api/account/patient/check/patient-number',
      dto,
    );
  },
  register(dto: PatientRegisterDto) {
    return mainApiClient.post<boolean>('/api/account/patient/register', dto);
  },
  findLoginId(dto: PatientFindLoginIdDto) {
    return mainApiClient.post<PatientFindLoginIdResp>(
      '/api/account/patient/find/login-id',
      dto,
    );
  },
  findPassword(dto: PatientFindPasswordDto) {
    return mainApiClient.post<PatientFindPasswordResp>(
      '/api/account/patient/find/password',
      dto,
    );
  },
};

export default patientAuthApi;
