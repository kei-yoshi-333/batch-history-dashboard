# Batch History Dashboard

定期バッチの実行結果を可視化するサーバーレスダッシュボードです。  
EventBridge による定期実行、Lambda によるバッチ処理、DynamoDB への保存、API Gateway を経由した取得、CloudFront + S3 によるフロント公開までを一貫して構築しました。

---

## URL

d2wglfkgeq0dmy.cloudfront.net

---

## 概要

本アプリケーションは、定期的に実行されるバッチ処理の結果を保存し、ブラウザから一覧で確認できるダッシュボードです。

実務でよくある以下のような運用を想定して作成しました。

- バッチが正常に動いているか確認したい
- 失敗した処理をすぐ把握したい
- 実行履歴を一覧で確認したい

---

## 構成図

本アプリケーションでは、フロントエンド配信、結果取得API、定期バッチ実行を分離した構成を採用しています。

- ユーザーは CloudFront 経由で S3 に配置したフロントエンドを読み込みます

- ブラウザ上の JavaScript が API Gateway の `/status` を呼び出し、Lambda（batch-status-api）経由で DynamoDB の結果を取得します

- EventBridge が一定間隔で Lambda（batch-runner-py）を起動し、バッチ実行結果を DynamoDB に保存します

![構成図](images/architecture.png)

---

## 使用技術

### AWS

- Lambda
- DynamoDB
- API Gateway (HTTP API)
- EventBridge
- S3
- CloudFront
- IAM
- CloudWatch Logs

### 開発

- Python（Lambda）
- JavaScript
- HTML / CSS
- Git
- GitHub

---

## 主な機能

### バッチの定期実行

EventBridge により一定間隔で Lambda を自動実行します。

rate(5 minutes)

---

### バッチ結果の保存

以下の情報を DynamoDB に保存します。

- batch_name  
- status  
- duration_ms  
- executed_at  
- message  

---

### API による結果取得

API Gateway を通してバッチ結果を取得できます。

GET /status

---

### ダッシュボード表示

ブラウザから以下を確認できます。

- バッチ名  
- 実行結果（SUCCESS / FAILED）  
- 実行時間  
- 実行日時  
- メッセージ  

---

## 技術選定の理由（アーキテクチャ設計）

本アプリケーションでは、定期的に実行されるバッチ処理とその履歴確認を目的としているため、サーバーレス構成を採用しました。

常時稼働するサーバーを用意するよりも、必要なタイミングで処理を実行するイベント駆動型の構成が適していると判断しました。

採用した理由は以下の通りです。

- EventBridge により定期実行を簡潔に実現できる
- Lambda によりサーバー管理なしでバッチ処理を実装できる
- DynamoDB によりシンプルなデータ保存が可能
- API Gateway により REST API を容易に公開できる
- S3 + CloudFront により低コストかつ高速なフロント配信が可能
- スケーラブルで拡張しやすい構成にできる

---

## 実装上の工夫

### Lambda のタイムアウト調整

バッチ処理の実行時間を考慮し、Lambda のタイムアウト設定を変更しました。

3秒 → 10秒

---

### IAM の最小権限設定

各 Lambda に対して必要最小限の権限のみを付与しました。

batch-runner:

dynamodb:PutItem  

batch-status-api:

dynamodb:Scan  

---

### フロントとバックエンドの分離

以下の構成を採用しました。

Backend:

API Gateway + Lambda  

Frontend:

S3 + CloudFront  

これにより：

- フロントとバックエンドを独立して管理可能  
- キャッシュによる高速表示  
- スケーラブルな構成  

を実現しました。

---

## 苦労した点

### Lambda デプロイ時のサイズ制限

Lambda のデプロイ時に 50MB 制限 を超える問題が発生しました。

そのため：

- 不要ファイル削除
- デプロイ構成の見直し
- 実装方法の調整

などを行い解決しました。

---

### IAM 権限エラーの解決

AccessDeniedException が発生したため、CloudWatch Logs を確認しながら必要な権限を特定し解決しました。

---

## 今後の改善予定

- Terraform による IaC 化
- GitHub Actions による CI/CD
- エラー通知（SNS / Slack）
- バッチ履歴の検索機能
- ステータスのグラフ表示

---

## セットアップ方法

git clone https://github.com/あなたのID/batch-history-dashboard  
cd batch-history-dashboard  

---

## 作者

クラウドエンジニアを目指して AWS を学習中です。  
サーバーレス構成の理解を深めるため、本アプリケーションを作成しました。