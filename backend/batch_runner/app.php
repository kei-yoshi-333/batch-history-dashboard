<?php

require __DIR__ . '/../../vendor/autoload.php';

use Aws\DynamoDb\DynamoDbClient;

$dynamoDb = new DynamoDbClient([
  'version' => 'latest',
  'region'  => 'ap-northeast-1'
]);

function saveResultToDynamoDb($dynamoDb, $result)
{
  $dynamoDb->putItem([
    'TableName' => 'batch_execution_results',
    'Item' => [
      'job_id' => ['S' => $result['job_id']],
      'batch_name' => ['S' => $result['batch_name']],
      'status' => ['S' => $result['status']],
      'duration_ms' => ['N' => (string)$result['duration_ms']],
      'message' => ['S' => $result['message']],
      'executed_at' => ['S' => $result['executed_at']]
    ]
  ]);
}

function generateJobId($batchName)
{
  return $batchName . '-' . date('YmdHis') . '-' . uniqid();
}
function runBatch($batchName)
{
  $startTime = microtime(true);
  $jobId = generateJobId($batchName);

  try {
    if ($batchName === 'user-sync') {
      usleep(1000000);
      $status = 'SUCCESS';
      $message = 'User sync completed';
    } elseif ($batchName === 'daily-report') {
      usleep(1500000);
      if (mt_rand(0, 1) === 0) {
        throw new Exception('Report generation failed');
      }
      $status = 'SUCCESS';
      $message = 'Report completed';
    } elseif ($batchName === 'cleanup-job') {
      usleep(500000);
      $status = 'SUCCESS';
      $message = 'Cleanup completed';
    } else {
      throw new Exception('Unknown batch');
    }
  } catch (Exception $e) {
    $status = 'FAILED';
    $message = $e->getMessage();
  }
  $durationMs = (int)((microtime(true) - $startTime) * 1000);
  return [
    'job_id' => $jobId,
    'batch_name' => $batchName,
    'status' => $status,
    'duration_ms' => $durationMs,
    'message' => $message,
    'executed_at' => gmdate('c')
  ];
}
$batches = [
  'user-sync',
  'daily-report',
  'cleanup-job'
];
$results = [];
foreach ($batches as $batch) {
  $result = runBatch($batch);
  $results[] = $result;
  saveResultToDynamoDb($dynamoDb, $result);
}

echo json_encode($results, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE);

file_put_contents(
  'results.json',
  json_encode($results, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE)
);
