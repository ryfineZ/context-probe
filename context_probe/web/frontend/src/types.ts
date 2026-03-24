export interface Provider {
  id?: number;
  name: string;
  type: string;
  base_url: string;
  model: string;
  api_key?: string;
}

export interface BoundaryResult {
  success: boolean;
  max_chars: number;
  max_tokens_estimate: number;
  iterations: number;
  details: Array<{
    iteration: number;
    chars: number;
    success: boolean;
    elapsed: number;
  }>;
}

export interface NeedleResult {
  success: boolean;
  accuracy: number;
  total_tests: number;
  successful_tests: number;
  char_count: number;
  needle: string;
  results: Array<{
    position: number;
    success: boolean;
    response: string;
    elapsed: number;
  }>;
}

export interface TpsResult {
  success: boolean;
  avg_tps: number;
  avg_throughput: number;
  test_sizes: number[];
  results: Array<{
    char_count: number;
    input_tokens: number;
    output_tokens: number;
    elapsed_seconds: number;
    tps: number;
    throughput: number;
    success: boolean;
  }>;
}

export interface StabilityResult {
  success: boolean;
  success_rate: number;
  total_runs: number;
  successful_runs: number;
  avg_elapsed: number;
  elapsed_stddev: number;
  char_count: number;
  results: Array<{
    run_index: number;
    success: boolean;
    elapsed_seconds: number;
    input_tokens: number;
    output_tokens: number;
  }>;
}

export interface TestReport {
  id: number;
  provider_name: string;
  test_type: string;
  success: boolean;
  created_at: string;
}

export interface TestReportDetail extends TestReport {
  params: Record<string, unknown>;
  results: Record<string, unknown>;
}

export type TestType = 'boundary' | 'needle' | 'tps' | 'stability';
