"""Tạo APK vỏ WebView (không cần Android SDK): sinh smali + manifest, build bằng apktool, ký bằng jarsigner/apksigtool."""
import os, sys, shutil, subprocess, json
from PIL import Image
APKTOOL=__import__('os').environ.get('APKTOOL','/tmp/apkt/apktool.jar')
def build(cfg, out_dir):
    pkg=cfg['pkg']; P=pkg.replace('.','/'); W=f'/tmp/apkbuild/{pkg}'
    shutil.rmtree(W,ignore_errors=True); os.makedirs(f'{W}/smali/{P}')
    # icons
    ic=Image.open(cfg['icon']).convert('RGBA')
    for d,s in [('mdpi',48),('hdpi',72),('xhdpi',96),('xxhdpi',144),('xxxhdpi',192)]:
        os.makedirs(f'{W}/res/mipmap-{d}',exist_ok=True); ic.resize((s,s),Image.LANCZOS).save(f'{W}/res/mipmap-{d}/ic_launcher.png')
    os.makedirs(f'{W}/res/values',exist_ok=True)
    open(f'{W}/res/values/strings.xml','w').write(f'<?xml version="1.0" encoding="utf-8"?>\n<resources><string name="app_name">{cfg["name"]}</string></resources>\n')
    open(f'{W}/res/values/styles.xml','w').write('<?xml version="1.0" encoding="utf-8"?>\n<resources><style name="AppTheme" parent="@android:style/Theme.Material.Light.NoActionBar"><item name="android:windowBackground">@color/bg</item><item name="android:statusBarColor">@color/bar</item><item name="android:navigationBarColor">@color/bg</item></style><color name="bg">'+cfg['bg']+'</color><color name="bar">'+cfg['bar']+'</color></resources>\n')
    open(f'{W}/AndroidManifest.xml','w').write(f'''<?xml version="1.0" encoding="utf-8" standalone="no"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="{pkg}" android:versionCode="{cfg['code']}" android:versionName="{cfg['ver']}">
    <uses-permission android:name="android.permission.INTERNET"/>
    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE"/>
    <application android:label="@string/app_name" android:icon="@mipmap/ic_launcher" android:theme="@style/AppTheme" android:hardwareAccelerated="true" android:allowBackup="false" android:usesCleartextTraffic="false">
        <activity android:name="{pkg}.MainActivity" android:configChanges="orientation|screenSize|keyboardHidden|screenLayout|uiMode" android:launchMode="singleTask" android:windowSoftInputMode="adjustResize">
            <intent-filter><action android:name="android.intent.action.MAIN"/><category android:name="android.intent.category.LAUNCHER"/></intent-filter>
        </activity>
    </application>
</manifest>
''')
    open(f'{W}/apktool.yml','w').write(f'''!!brut.androlib.meta.MetaInfo
apkFileName: app.apk
compressionType: false
doNotCompress:
- resources.arsc
- png
isFrameworkApk: false
packageInfo:
  forcedPackageId: '127'
  renameManifestPackage: null
sdkInfo:
  minSdkVersion: '24'
  targetSdkVersion: '29'
sharedLibrary: false
sparseResources: false
unknownFiles: {{}}
usesFramework:
  ids:
  - 1
  tag: null
version: 2.4.1
versionInfo:
  versionCode: '{cfg['code']}'
  versionName: {cfg['ver']}
''')
    A=f'L{P}/MainActivity;'; B=f'L{P}/Bridge;'; BN=cfg['bridge']
    open(f'{W}/smali/{P}/MainActivity.smali','w').write(f'''.class public {A}
.super Landroid/app/Activity;

.field private wv:Landroid/webkit/WebView;
.field private br:{B}

.method public constructor <init>()V
    .registers 1
    invoke-direct {{p0}}, Landroid/app/Activity;-><init>()V
    return-void
.end method

.method protected onCreate(Landroid/os/Bundle;)V
    .registers 7
    invoke-super {{p0, p1}}, Landroid/app/Activity;->onCreate(Landroid/os/Bundle;)V
    new-instance v0, Landroid/webkit/WebView;
    invoke-direct {{v0, p0}}, Landroid/webkit/WebView;-><init>(Landroid/content/Context;)V
    iput-object v0, p0, {A}->wv:Landroid/webkit/WebView;
    invoke-virtual {{v0}}, Landroid/webkit/WebView;->getSettings()Landroid/webkit/WebSettings;
    move-result-object v1
    const/4 v2, 0x1
    invoke-virtual {{v1, v2}}, Landroid/webkit/WebSettings;->setJavaScriptEnabled(Z)V
    invoke-virtual {{v1, v2}}, Landroid/webkit/WebSettings;->setDomStorageEnabled(Z)V
    invoke-virtual {{v1, v2}}, Landroid/webkit/WebSettings;->setDatabaseEnabled(Z)V
    const/4 v3, 0x0
    invoke-virtual {{v1, v3}}, Landroid/webkit/WebSettings;->setMediaPlaybackRequiresUserGesture(Z)V
    invoke-virtual {{v1}}, Landroid/webkit/WebSettings;->getUserAgentString()Ljava/lang/String;
    move-result-object v3
    new-instance v4, Ljava/lang/StringBuilder;
    invoke-direct {{v4}}, Ljava/lang/StringBuilder;-><init>()V
    invoke-virtual {{v4, v3}}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const-string v3, " {BN}/{cfg['ver']}"
    invoke-virtual {{v4, v3}}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {{v4}}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    move-result-object v3
    invoke-virtual {{v1, v3}}, Landroid/webkit/WebSettings;->setUserAgentString(Ljava/lang/String;)V
    new-instance v1, Landroid/webkit/WebViewClient;
    invoke-direct {{v1}}, Landroid/webkit/WebViewClient;-><init>()V
    invoke-virtual {{v0, v1}}, Landroid/webkit/WebView;->setWebViewClient(Landroid/webkit/WebViewClient;)V
    new-instance v1, Landroid/webkit/WebChromeClient;
    invoke-direct {{v1}}, Landroid/webkit/WebChromeClient;-><init>()V
    invoke-virtual {{v0, v1}}, Landroid/webkit/WebView;->setWebChromeClient(Landroid/webkit/WebChromeClient;)V
    new-instance v1, {B}
    invoke-direct {{v1, p0}}, {B}-><init>(Landroid/app/Activity;)V
    iput-object v1, p0, {A}->br:{B}
    const-string v2, "{BN}"
    invoke-virtual {{v0, v1, v2}}, Landroid/webkit/WebView;->addJavascriptInterface(Ljava/lang/Object;Ljava/lang/String;)V
    invoke-virtual {{p0, v0}}, {A}->setContentView(Landroid/view/View;)V
    const-string v1, "{cfg['url']}"
    invoke-virtual {{v0, v1}}, Landroid/webkit/WebView;->loadUrl(Ljava/lang/String;)V
    return-void
.end method

.method public onBackPressed()V
    .registers 2
    iget-object v0, p0, {A}->wv:Landroid/webkit/WebView;
    if-eqz v0, :sup
    invoke-virtual {{v0}}, Landroid/webkit/WebView;->canGoBack()Z
    move-result v1
    if-eqz v1, :sup
    invoke-virtual {{v0}}, Landroid/webkit/WebView;->goBack()V
    return-void
    :sup
    invoke-super {{p0}}, Landroid/app/Activity;->onBackPressed()V
    return-void
.end method

.method protected onDestroy()V
    .registers 2
    iget-object v0, p0, {A}->br:{B}
    if-eqz v0, :n1
    invoke-virtual {{v0}}, {B}->shutdown()V
    :n1
    iget-object v0, p0, {A}->wv:Landroid/webkit/WebView;
    if-eqz v0, :n2
    invoke-virtual {{v0}}, Landroid/webkit/WebView;->destroy()V
    :n2
    invoke-super {{p0}}, Landroid/app/Activity;->onDestroy()V
    return-void
.end method
''')
    JI='''    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
'''
    open(f'{W}/smali/{P}/Bridge.smali','w').write(f'''.class public {B}
.super Ljava/lang/Object;
.implements Landroid/speech/tts/TextToSpeech$OnInitListener;

.field private act:Landroid/app/Activity;
.field private tts:Landroid/speech/tts/TextToSpeech;
.field private volatile ok:Z

.method public constructor <init>(Landroid/app/Activity;)V
    .registers 4
    invoke-direct {{p0}}, Ljava/lang/Object;-><init>()V
    iput-object p1, p0, {B}->act:Landroid/app/Activity;
    :try_start
    new-instance v0, Landroid/speech/tts/TextToSpeech;
    invoke-direct {{v0, p1, p0}}, Landroid/speech/tts/TextToSpeech;-><init>(Landroid/content/Context;Landroid/speech/tts/TextToSpeech$OnInitListener;)V
    iput-object v0, p0, {B}->tts:Landroid/speech/tts/TextToSpeech;
    :try_end
    .catch Ljava/lang/Throwable; {{:try_start .. :try_end}} :c
    :c
    return-void
.end method

.method public onInit(I)V
    .registers 6
    if-nez p1, :bad
    iget-object v0, p0, {B}->tts:Landroid/speech/tts/TextToSpeech;
    if-eqz v0, :bad
    new-instance v1, Ljava/util/Locale;
    const-string v2, "vi"
    const-string v3, "VN"
    invoke-direct {{v1, v2, v3}}, Ljava/util/Locale;-><init>(Ljava/lang/String;Ljava/lang/String;)V
    invoke-virtual {{v0, v1}}, Landroid/speech/tts/TextToSpeech;->setLanguage(Ljava/util/Locale;)I
    move-result v2
    if-ltz v2, :bad
    const v3, 0x3f733333
    invoke-virtual {{v0, v3}}, Landroid/speech/tts/TextToSpeech;->setSpeechRate(F)I
    const/4 v3, 0x1
    iput-boolean v3, p0, {B}->ok:Z
    :bad
    return-void
.end method

.method public hasVi()Z
{JI}    .registers 2
    iget-boolean v0, p0, {B}->ok:Z
    return v0
.end method

.method public speak(Ljava/lang/String;)V
{JI}    .registers 6
    iget-boolean v0, p0, {B}->ok:Z
    if-eqz v0, :x
    iget-object v0, p0, {B}->tts:Landroid/speech/tts/TextToSpeech;
    const/4 v1, 0x0
    const/4 v2, 0x0
    const-string v3, "u"
    invoke-virtual {{v0, p1, v1, v2, v3}}, Landroid/speech/tts/TextToSpeech;->speak(Ljava/lang/CharSequence;ILandroid/os/Bundle;Ljava/lang/String;)I
    :x
    return-void
.end method

.method public speakLang(Ljava/lang/String;Ljava/lang/String;)V
{JI}    .registers 7
    iget-object v0, p0, {B}->tts:Landroid/speech/tts/TextToSpeech;
    if-eqz v0, :x
    invoke-static {{p2}}, Ljava/util/Locale;->forLanguageTag(Ljava/lang/String;)Ljava/util/Locale;
    move-result-object v1
    invoke-virtual {{v0, v1}}, Landroid/speech/tts/TextToSpeech;->setLanguage(Ljava/util/Locale;)I
    const/4 v1, 0x0
    const/4 v2, 0x0
    const-string v3, "u"
    invoke-virtual {{v0, p1, v1, v2, v3}}, Landroid/speech/tts/TextToSpeech;->speak(Ljava/lang/CharSequence;ILandroid/os/Bundle;Ljava/lang/String;)I
    :x
    return-void
.end method

.method public isSpeaking()Z
{JI}    .registers 2
    iget-object v0, p0, {B}->tts:Landroid/speech/tts/TextToSpeech;
    if-eqz v0, :f
    invoke-virtual {{v0}}, Landroid/speech/tts/TextToSpeech;->isSpeaking()Z
    move-result v0
    return v0
    :f
    const/4 v0, 0x0
    return v0
.end method

.method public stop()V
{JI}    .registers 2
    iget-object v0, p0, {B}->tts:Landroid/speech/tts/TextToSpeech;
    if-eqz v0, :x
    invoke-virtual {{v0}}, Landroid/speech/tts/TextToSpeech;->stop()I
    :x
    return-void
.end method

.method public share(Ljava/lang/String;)V
{JI}    .registers 5
    new-instance v0, Landroid/content/Intent;
    const-string v1, "android.intent.action.SEND"
    invoke-direct {{v0, v1}}, Landroid/content/Intent;-><init>(Ljava/lang/String;)V
    const-string v1, "text/plain"
    invoke-virtual {{v0, v1}}, Landroid/content/Intent;->setType(Ljava/lang/String;)Landroid/content/Intent;
    const-string v1, "android.intent.extra.TEXT"
    invoke-virtual {{v0, v1, p1}}, Landroid/content/Intent;->putExtra(Ljava/lang/String;Ljava/lang/String;)Landroid/content/Intent;
    const-string v1, "Gửi qua"
    invoke-static {{v0, v1}}, Landroid/content/Intent;->createChooser(Landroid/content/Intent;Ljava/lang/CharSequence;)Landroid/content/Intent;
    move-result-object v0
    const/high16 v1, 0x10000000
    invoke-virtual {{v0, v1}}, Landroid/content/Intent;->addFlags(I)Landroid/content/Intent;
    iget-object v1, p0, {B}->act:Landroid/app/Activity;
    invoke-virtual {{v1, v0}}, Landroid/app/Activity;->startActivity(Landroid/content/Intent;)V
    return-void
.end method

.method public openUrl(Ljava/lang/String;)V
{JI}    .registers 5
    new-instance v0, Landroid/content/Intent;
    const-string v1, "android.intent.action.VIEW"
    invoke-static {{p1}}, Landroid/net/Uri;->parse(Ljava/lang/String;)Landroid/net/Uri;
    move-result-object v2
    invoke-direct {{v0, v1, v2}}, Landroid/content/Intent;-><init>(Ljava/lang/String;Landroid/net/Uri;)V
    const/high16 v1, 0x10000000
    invoke-virtual {{v0, v1}}, Landroid/content/Intent;->addFlags(I)Landroid/content/Intent;
    iget-object v1, p0, {B}->act:Landroid/app/Activity;
    invoke-virtual {{v1, v0}}, Landroid/app/Activity;->startActivity(Landroid/content/Intent;)V
    return-void
.end method

.method public shutdown()V
    .registers 2
    iget-object v0, p0, {B}->tts:Landroid/speech/tts/TextToSpeech;
    if-eqz v0, :x
    invoke-virtual {{v0}}, Landroid/speech/tts/TextToSpeech;->shutdown()V
    :x
    return-void
.end method
''')
    unsigned=f'{W}/unsigned.apk'
    r=subprocess.run(['java','-jar',APKTOOL,'b',W,'-o',unsigned],capture_output=True,text=True)
    print(r.stdout[-1500:],r.stderr[-2500:])
    if r.returncode: sys.exit('build failed')
    return unsigned
if __name__=='__main__':
    cfg=json.load(open(sys.argv[1])); print(build(cfg,None))
