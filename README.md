# Batch History Dashboard

定期バッチの実行結果を可視化するサーバーレスダッシュボードです。
EventBridge によるスケジュール実行、Lambda によるバッチ処理と結果取得 API、DynamoDB によるデータ保存、S3 + CloudFront によるフロントエンド配信までを一貫して構築しました。

単に画面を表示するだけではなく
**「定期実行される処理の結果を保存し、API 経由で取得し、ブラウザで確認できる」**
という実務でもよくある運用監視・履歴確認のユースケースを意識して設計しています。

---

## URL

## https://d2wglfkgeq0dmy.cloudfront.net

## 概要

本アプリケーションは、定期的に実行されるバッチ処理の結果を保存し、ブラウザから一覧で確認できるダッシュボードです。
以下のような実務上のニーズを想定して作成しました。  
- バッチが正常に動いているか確認したい失敗した処理をすぐ把握したい  
- 実行履歴を一覧で確認したいバッチ更新処理と結果取得処理を分離したい  

---

## 構成図

また、本アプリケーションでは、**フロントエンド配信**、**結果取得 API**、**定期バッチ実行** を分離した構成を採用しています。

ユーザーは CloudFront 経由で S3 に配置したフロントエンドを読み込みます。
ブラウザ上の JavaScript が API Gateway の /status を呼び出し、Lambda（batch-status-api）経由で DynamoDB の結果を取得します。
EventBridge が一定間隔で Lambda（batch-runner-py）を起動し、バッチ実行結果を DynamoDB に保存します。
![構成図](images/architecture.png)

---

## ADR

技術選定の詳細は以下の ADR に記載しています。
- [ADR-001: サーバーレスアーキテクチャの採用](docs/adr/001-use-serverless-architecture.md)

- [ADR-002: 実行結果保存先として DynamoDB を採用する](docs/adr/002-use-dynamodb.md)

---

## 使用技術

### AWS

- Lambda  
- DynamoDB  
- API Gateway (HTTP API)  
- EventBridge  
- S3CloudFront  
- IAM  
- CloudWatch Logs  

### 開発

## Python（Lambda）JavaScriptHTML / CSSGitGitHub

## 主な機能

### 1. バッチの定期実行

EventBridge により一定間隔で Lambda を自動実行します。
rate(5 minutes)

### 2. バッチ結果の保存

以下の情報を DynamoDB に保存します。
batch_namestatusduration_msexecuted_atmessage

### 3. API による結果取得

API Gatewayを通してバッチ結果を取得できます。
GET /status

### 4. ダッシュボード表示

ブラウザから以下を確認できます。
バッチ名実行結果（SUCCESS / FAILED）実行時間実行日時メッセージ

---

## 技術選定の理由（アーキテクチャ設計）

本アプリケーションでは、定期実行されるバッチ処理と、その履歴確認機能を低コストかつ低運用負荷で実現するため、サーバーレス構成を採用しました。

常時稼働するサーバーを用意するよりも、必要なタイミングで処理を実行するイベント駆動型の構成が今回の要件に適していると判断しています。

主な選定理由は以下の通りです。
EventBridge により定期実行をシンプルに実現できるLambda によりサーバー管理なしでバッチ処理と API を実装できるDynamoDB によりシンプルな実行履歴データを保存できる。

API Gateway により結果取得 API を容易に公開できる。  
S3 + CloudFront により低コストかつ高速にフロントエンドを配信できる。  
構成全体を AWS マネージドサービスで揃えることで、責務分離と拡張性を確保できる。

また、フロント配信、データ取得、定期更新を分けることで、以下の責務分離を意識しました。
- CloudFront + S3: フロントエンド配信
- API Gateway + Lambda: 結果取得
- APIEventBridge + Lambda: 定期バッチ実行
- DynamoDB: 共通データストア

---

## 実装上の工夫

### Lambda のタイムアウト調整

バッチ処理の実行時間を考慮し、Lambda のタイムアウト設定を見直しました。
3秒 → 10秒
最初はタイムアウトにより処理が失敗したため、CloudWatch Logs を確認し、処理時間に応じて適切な設定に変更しました。

### IAM の最小権限設定

各 Lambda に対して必要最小限の権限のみを付与しました。
- batch-runner-py :dynamodb:PutItem
- batch-status-api :dynamodb:Scan
機能ごとに権限を分けることで、ロールの責務を明確にしています。

### フロントとバックエンドの分離

以下の構成を採用しました。
- Backend:API Gateway + Lambda
-Frontend:S3 + CloudFront
これにより、以下を実現しました。
フロントとバックエンドを独立して管理可能静的配信と API を責務分離できるCloudFront による高速表示将来的な拡張に対応しやすい構成

---

## 苦労した点

### Lambda デプロイ時のサイズ制限

実装初期に、Lambda デプロイ時のサイズ制限によりそのままではデプロイできない問題が発生しました。
そのため、以下の対応を行いました。
不要ファイルの削除デプロイ構成の見直し実装方法の調整
この過程で、単に実装するだけでなく、
**クラウドサービス固有の制約を理解しながら構成を見直す** 
必要があることを学びました。

### IAM 権限エラーの解決

AccessDeniedException が発生したため、CloudWatch Logs を確認しながら、どの Lambda がどのアクションを必要としているのかを切り分け、必要な権限のみを追加して解決しました。
この対応を通して、**Lambda 実行ロールと最小権限設計の重要性** を実践的に学びました。

---

## 今後の改善予定

- Terraform による IaC 化  
- GitHub Actions による CI/CD
- エラー通知（SNS / Slack）  
- バッチ履歴の検索機能ステータスのグラフ表示API と CloudFront の接続経路整理による構成改善

## セットアップ方法

bash
git clone https://github.com/kei-yoshi-333/batch-history-dashboardcd batch-history-dashboard

# コメント

クラウドエンジニアを目指して AWS を学習中です。  
サーバーレス構成の理解を深めるため、本アプリケーションを作成しました。
