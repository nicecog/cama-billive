import React, { useState, useEffect, useRef } from 'react';
import { View, SafeAreaView, StyleSheet, BackHandler } from 'react-native';
import { WebView } from 'react-native-webview';
import { useNavigation, useRoute } from '@react-navigation/native';

/** Types **/
import { MainBottomTabNavigationProps } from '@/navigations/MainBottomTabNavigation';

/** Components **/
import FullScreenLoader from '@/components/Loaders/FullscrennLoader';
//import LogoHeader from '@/components/Headers/LogoHeader';
import LeftBackHeader from '@/components/Headers/LeftBackHeader';

/** Styles **/

/** Hooks **/
import { useIsFocused, useFocusEffect } from '@react-navigation/native';
import { adminUrl } from '@/services/apis/mainApiClient';

/** Services **/

/** Utils **/
import Tts from 'react-native-tts';

/** Assets **/

interface PageState {}
import { useAccountValue } from '@/hooks/recoil/useAccountMeRecoilState';

const WellbeingMainScreen: React.FC<
  MainBottomTabNavigationProps<'WellbeingMainScreen'>
> = ({ navigation: { navigate }, route }) => {
  const isFocused = useIsFocused();
  const webviewRef = useRef<WebView | null>(null);
  const [loading, setLoading] = useState(true);
  const [topMenu, setTopMenu] = useState(false);
  const account = useAccountValue();
  let paramsCategoryCd = route.params.categoryCd;
  const navigation = useNavigation();
  const [isHidden, setIsHidden] = useState(false);
  const routesParams = useRoute();

  const toggleBottomTabBar = () => {
    navigation.setOptions({
      tabBarStyle: { display: isHidden ? 'flex' : 'none' },
    });
    setIsHidden(prevState => !prevState);
    //console.log(' isHidden =>' + isHidden);
  };

  const onPressHardwareBackButton = () => {
    //console.log(' routesParams.name =>' + routesParams.name);
    if (routesParams.name === 'WellbeingMainScreen') {
      return false; //BackKey 비활성(true)
    } else {
      return false;
    }
  };

  useFocusEffect(
    //화면으로 들어왔을때
    React.useCallback(() => {
      //console.log('들어옴1');
      //toggleBottomTabBar();
      BackHandler.addEventListener(
        'hardwareBackPress',
        onPressHardwareBackButton,
      );
      return () => {
        //console.log('나감1');
        //toggleBottomTabBar();
        BackHandler.removeEventListener(
          'hardwareBackPress',
          onPressHardwareBackButton,
        );
      };
    }, []),
  );
  //console.log('paramsCategoryCd => ' + paramsCategoryCd);
  //console.log('WellbeingMainScreen account.loginId => ' + account.loginId);
  // console.log('adminUrl => ' + adminUrl);

  useEffect(() => {
    if (isFocused && !loading) {
      webviewRef.current?.reload();
    }
  }, [isFocused]);

  //const uri =
  // 'https://www.figma.com/proto/CvHPG4RwkmE9mZ3LjJACc1/20230908_CAMA-Plus-%EB%B3%B5%EC%82%AC%EB%B3%B8?page-id=333%3A3864&type=design&node-id=740-4317&viewport=1374%2C-922%2C0.14&t=uwrqbJRFYggHVdhJ-1&scaling=scale-down&starting-point-node-id=740%3A4317&show-proto-sidebar=1&mode=design';
  //const uri =
  //  'https://www.figma.com/proto/CvHPG4RwkmE9mZ3LjJACc1/20230908_CAMA-Plus-%EB%B3%B5%EC%82%AC%EB%B3%B8?page-id=333%3A3864&type=design&node-id=504-5536&viewport=1374%2C-922%2C0.14&t=uwrqbJRFYggHVdhJ-1&scaling=scale-down&starting-point-node-id=740%3A4317&show-proto-sidebar=1';
  const handleOnMessage = e => {
    const handleData = e.nativeEvent.data;
    //console.log('handleData =>' + handleData);

    if (handleData === 'navigationStateChange') {
      //console.log('navigationStateChange');
      setTopMenu(false);
    } else {
      const obj = JSON.parse(handleData);
      let sentence = obj.data;
      let type = obj.type; //S:시작, P:멈춤.
      //console.log('handleOnMessage Type =>' + type);
      //console.log('handleOnMessage data =>' + sentence);

      Tts.setDefaultLanguage('ko-KR');
      if (type === 'TS') {
        Tts.stop();
        Tts.speak(sentence);
      } else if (type === 'TP') {
        Tts.stop();
      } else if (type === 'BS') {
        setTopMenu(true);
        toggleBottomTabBar();
      } else {
        setTopMenu(false);
        toggleBottomTabBar();
      }
    }
  };

  const wellbingUrl = () => {
    let url = '';

    if (paramsCategoryCd === 'M') {
      url = `${adminUrl}/webview/coaching/wellbeing/${account.loginId}`;
    }
    console.log('url : ' + url);
    return url;
  };

  return (
    <SafeAreaView
      style={{ position: 'relative', flex: 1, backgroundColor: '#FFF' }}
    >
      {loading && <FullScreenLoader />}
      {/*<LeftBackHeader title="웰빙자원" /> */}
      <View style={{ position: 'relative', flex: 1 }}>
        <WebView
          ref={webviewRef}
          source={{
            uri: `${wellbingUrl()}`,
          }}
          //source={{ uri: uri }}
          onMessage={handleOnMessage}
          textZoom={100}
          allowsInlineMediaPlayback={true}
          javaScriptEnabled
          onLoad={() => setLoading(false)}
          injectedJavaScript={`
             (function() {
                function wrap(fn) {
                  return function wrapper() {
                    var res = fn.apply(this, arguments);
                    window.ReactNativeWebView.postMessage('navigationStateChange');
                    return res;
                  }
                }
    
                history.pushState = wrap(history.pushState);
                history.replaceState = wrap(history.replaceState);
                window.addEventListener('popstate', function() {
                  window.ReactNativeWebView.postMessage('navigationStateChange');
                });
              })();   
              true;
           `}
        />
      </View>
    </SafeAreaView>
  );
};

export default WellbeingMainScreen;

const styles = StyleSheet.create({});
