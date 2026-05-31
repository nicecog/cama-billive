import { HospitalService } from '@/constants/enums';

export interface AccountHospitalInfo {
  hospitalName: string;
  hospitalSeq: number;
  status: HospitalService;
}
