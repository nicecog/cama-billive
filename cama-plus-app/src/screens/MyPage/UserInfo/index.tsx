import React, { useState, useEffect, Fragment } from 'react';
import { View, SafeAreaView, StyleSheet, TouchableOpacity } from 'react-native';

/** Types **/
import { MainNavigationScreenProps } from '@/navigations/MainNavigation';

/** Components **/
import LeftBackHeader from '@/components/Headers/LeftBackHeader';
import InfoRow from '@/screens/MyPage/UserInfo/InfoRow';
import ConfirmModal from '@/components/Modals/ConfirmModal';
import PolicyView from '@/screens/MyPage/UserInfo/PolicyView';

/** Hooks **/
import { removeTokenEncryptedStorage } from '@/storages/tokenStorage';
import { useSetAuthState } from '@/hooks/recoil/useAuthRecoilHooks';
import { useAccountState } from '@/hooks/recoil/useAccountMeRecoilState';

/** Styles **/
import {
  viewStyles,
  borderStyles,
  modalStyles,
} from '@/components/_StyleSheets';
import { Inter400Text } from '@/components/Texts/InterText';

/** Services **/
import accountApi from '@/services/apis/account';

/** Helpers **/
import { showAlertMessage } from '@/utils/alertMessage';
import { defaultAccount } from '@/stores/accountMeState';

/** Assets **/
import IC_INDICATOR from '@/assets/icons/buttons/ic_indicator.svg';

type ConfirmType = 'WITHDRAW';

interface PageState {
  showConfirmModal: boolean;
  confirmType: ConfirmType;
}

const UserInfoScreen: React.FC<MainNavigationScreenProps<'UserInfoScreen'>> = ({
  navigation: { navigate },
}) => {
  const setAuthState = useSetAuthState();
  const [account, setAccountState] = useAccountState();
  const [state, setState] = useState<PageState>({
    showConfirmModal: false,
    confirmType: 'WITHDRAW',
  });

  const changeState = (newState: Partial<PageState>) => {
    setState(prev => ({
      ...prev,
      ...newState,
    }));
  };

  const onLogout = () => {
    accountApi
      .resetFirebaseToken()
      .then(() => {
        removeTokenEncryptedStorage()
          .then(() => {
            setAuthState('loggedOut');
            setAccountState(defaultAccount);
          })
          .catch(err => console.log({ err }));
      })
      .catch(err => console.log({ err }));
  };

  const onWithdraw = () => {
    accountApi
      .withdrawalAccount()
      .then(res => {
        if (res) {
          changeState({ showConfirmModal: false });
          setTimeout(() => {
            onLogout();
          }, 500);
        }
      })
      .catch(err => {
        showAlertMessage({
          message: err,
        });
      });
  };

  const { showConfirmModal, confirmType } = state;

  return (
    <SafeAreaView style={{ flex: 1, backgroundColor: '#FFF' }}>
      <LeftBackHeader title="" />
      <View style={styles.workView}>
        <View style={{ paddingVertical: 24, paddingHorizontal: 16 }}>
          <View
            style={[
              borderStyles.basicBorder,
              styles.sectionView,
              // viewStyles.columnJcBetween,
              // { height: 222 },
            ]}
          >
            <InfoRow label={'이름'} value={account.name} />
            <InfoRow label={'전화번호'} value={account.phone} />
            <InfoRow label={'생년월일'} value={account.birth} />
            {/*<InfoRow*/}
            {/*  label={'환자 관리 코드'}*/}
            {/*  value={`${account.seq}`}*/}
            {/*  borderBottom={false}*/}
            {/*/>*/}
            {/*<InfoRow*/}
            {/*  label={'배정 매니저'}*/}
            {/*  value={'박카마'}*/}
            {/*  borderBottom={false}*/}
            {/*/>*/}
          </View>
          {/*
          <PolicyView
            onPressPrivacy={() => {
              navigate('TermsOfUseServiceScreen', {
                title: '개인정보 처리방침',
                //uri: 'https://glass-college-44b.notion.site/1909744ac3ce4481b8da52796ae15a6f?pvs=4',
                uri: 'https://upbeat-vicuna-052.notion.site/941c4b7999e54b89be027218ca60ca99?pvs=4',
              });
            }}
            onPressTerms={() => {
              navigate('TermsOfUseServiceScreen', {
                title: '서비스 이용약관',
                //uri: 'https://glass-college-44b.notion.site/fb3d9b74c7524072ae4dcc7b52c51231?pvs=4',
                uri: 'https://upbeat-vicuna-052.notion.site/c62f5d4eb76442f99868f7c3434e20d7?pvs=4',
              });
            }}
          />
          */}
          <View style={{ marginTop: 8 }}>
            <TouchableOpacity
              style={[
                borderStyles.basicBorder,
                styles.sectionView,
                viewStyles.rowAiCenterJcBetween,
                styles.buttonView,
              ]}
              onPress={onLogout}
            >
              <Inter400Text style={{ fontSize: 18, color: '#696969' }}>
                로그아웃
              </Inter400Text>
              <IC_INDICATOR />
            </TouchableOpacity>
          </View>
        </View>
        <TouchableOpacity
          style={[
            viewStyles.rowAiCenterJcCenter,
            styles.buttonView,
            {
              position: 'absolute',
              left: 16,
              right: 16,
              bottom: 24,
            },
          ]}
          onPress={() => {
            changeState({
              showConfirmModal: true,
              confirmType: 'WITHDRAW',
            });
          }}
        >
          <Inter400Text
            style={{
              fontSize: 18,
              color: '#696969',
              textDecorationLine: 'underline',
            }}
          >
            회원탈퇴
          </Inter400Text>
        </TouchableOpacity>
        <ConfirmModal
          showModal={showConfirmModal}
          cancelLabel={'아니오'}
          doneLabel={'예'}
          onPressDone={() => {
            if (confirmType === 'WITHDRAW') {
              onWithdraw();
            }
          }}
          onPressCancel={() => {
            if (confirmType === 'WITHDRAW') {
              changeState({ showConfirmModal: false });
            }
          }}
        >
          {confirmType === 'WITHDRAW' && (
            <Fragment>
              <Inter400Text style={modalStyles.msgLabel}>
                회원 탈퇴 시 계정 정보 및 진행중인 암정보 가이드 설정이 모두
                삭제되고 복구가 불가능합니다.
              </Inter400Text>
              <Inter400Text style={[modalStyles.msgLabel]}>
                정말 회원 탈퇴 하시겠습니까?
              </Inter400Text>
            </Fragment>
          )}
        </ConfirmModal>
      </View>
      <View style={styles.bizView}>
        <Inter400Text style={{ fontSize: 11, color: '#696969' }}>
          (주) 휴딧
        </Inter400Text>
        <Inter400Text style={{ fontSize: 11, color: '#696969' }}>
          대표 : 한덕현 | 사업자번호 : 368-86-03038
        </Inter400Text>
        <Inter400Text style={{ fontSize: 11, color: '#696969' }}>
          주소 : 서울특별시 동작구 흑석로 109. 3층 | 02-6299-3877
        </Inter400Text>
      </View>
    </SafeAreaView>
  );
};

export default UserInfoScreen;

const styles = StyleSheet.create({
  sectionView: {
    paddingHorizontal: 16,
    paddingVertical: 8,
  },
  buttonView: {
    paddingVertical: 16,
  },
  workView: {
    flex: 15,
  },
  bizView: {
    flex: 1,
    paddingHorizontal: 20,
    paddingVertical: 10,
    paddingBottom: 20,
    backgroundColor: '#EAEAEA',
  },
});
