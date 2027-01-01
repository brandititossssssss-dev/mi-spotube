name: Crear APK

on:
  workflow_dispatch:

permissions:
  contents: read

jobs:
  apk:
    runs-on: ubuntu-latest
    timeout-minutes: 90
    steps:
      - name: Nuestros cambios
        uses: actions/checkout@v7
        with:
          path: nuestro

      - name: Código de Spotube
        uses: actions/checkout@v7
        with:
          repository: team-spotube/spotube
          ref: 4f6b0c433c02f4423675760f90a76acf75ff488b
          path: app

      - name: Aplicar cambios
        run: python3 nuestro/aplicar.py app

      - run: sudo apt-get update && sudo apt-get install -y libasound2-dev pkg-config

      - uses: actions/setup-java@v6
        with:
          distribution: temurin
          java-version: 21

      - uses: dtolnay/rust-toolchain@1.99.1

      - uses: gradle/actions/setup-gradle@v6

      # La misma firma en cada compilación, para poder actualizar sin desinstalar
      - uses: actions/cache@v6
        with:
          path: ~/.android/debug.keystore
          key: firma-debug-v1

      - name: Crear firma si no existe
        run: |
          mkdir -p ~/.android
          test -f ~/.android/debug.keystore || keytool -genkeypair -keystore ~/.android/debug.keystore \
            -storepass android -keypass android -alias androiddebugkey \
            -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Android Debug,O=Android,C=US"

      - name: Compilar APK
        working-directory: app
        shell: bash
        run: |
          chmod +x gradlew
          ./gradlew :composeApp:assembleStableDebug 2>&1 | tee build.log || {
            echo "===== ERRORES ====="
            grep -E -A5 "^e:|What went wrong" build.log
            exit 1
          }

      - uses: actions/upload-artifact@v7
        with:
          name: spotube-nuestro
          path: app/composeApp/build/outputs/apk/stable/debug/*.apk
