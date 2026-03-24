export const translations = {
  en: {
    // Sidebar
    dashboard: 'DASHBOARD',
    runTest: 'RUN TEST',
    history: 'HISTORY',
    config: 'CONFIG',
    systemReady: 'System Ready',

    // Home
    version: 'v0.1.0',
    productionReady: 'Production Ready',
    heroTitle1: 'Test Your Model\'s',
    heroTitle2: 'Real Context Window',
    heroDesc: 'Validate API provider claims with scientific testing. Measure actual context limits, retrieval accuracy, and throughput performance.',
    startTesting: 'Start Testing',
    viewReports: 'View Reports',

    // Test Types
    boundaryTest: 'Boundary Test',
    haystackTest: 'Needle Test',
    tpsPerformance: 'TPS Performance',
    stabilityTest: 'Stability Test',
    binarySearch: 'Binary Search',
    positionRetrieval: 'Position Retrieval',
    throughputTest: 'Throughput Test',
    consistencyCheck: 'Consistency Check',
    boundaryDesc: 'Find the maximum context window size through binary search. Identifies the real limit vs claimed limit.',
    haystackDesc: 'Find specific information in a large context. Tests retrieval ability at different positions.',
    tpsDesc: 'Measure tokens per second at different input sizes. Evaluate streaming performance.',
    stabilityDesc: 'Run repeated tests to verify consistent behavior. Detect flaky responses.',
    runTestBtn: 'RUN TEST',

    // Stats
    testsAvailable: 'Tests Available',
    providersSupported: 'Providers Supported',
    apiCompatible: 'API Compatible',
    accuracy: 'Accuracy',
    positions: 'positions',
    sizes: 'sizes',
    runs: 'runs',

    // Test Page
    providerConfig: 'Provider Configuration',
    testSelection: 'Test Selection',
    boundaryParams: 'Boundary Test Parameters',
    minChars: 'Min Chars',
    maxChars: 'Max Chars',
    tolerance: 'Tolerance',
    executeTests: 'Execute Tests',
    runningTests: 'Running Tests...',
    testFailed: 'Test Failed',
    testResults: 'Test Results',
    copyJson: 'Copy JSON',
    maxCharacters: 'Max Characters',
    estTokens: 'Est. Tokens',
    iterations: 'Iterations',
    passedTests: 'Passed Tests',

    // Form Labels
    name: 'Name',
    type: 'Type',
    apiEndpoint: 'API Endpoint',
    model: 'Model',
    apiKey: 'API Key',
    namePlaceholder: 'e.g., OpenAI GPT-4',
    endpointPlaceholder: 'https://api.openai.com/v1',
    modelPlaceholder: 'gpt-4-turbo',
    keyPlaceholder: 'sk-...',

    // Provider Types
    openaiCompatible: 'OpenAI Compatible',
    anthropicClaude: 'Anthropic Claude',
    ollamaLocal: 'Ollama (Local)',
    vllmServer: 'vLLM Server',

    // Reports
    testHistory: 'Test History',
    viewAndAnalyze: 'View and analyze past test results',
    refresh: 'Refresh',
    noTestHistory: 'No Test History',
    runFirstTest: 'Run your first test to see results here.',
    loading: 'Loading...',
    date: 'Date',
    actions: 'Actions',
    report: 'Report',
    success: 'Success',
    failed: 'Failed',

    // Providers Page
    providerConfiguration: 'Provider Configuration',
    manageSettings: 'Manage your LLM provider settings',
    configurationFile: 'Configuration File',
    providersConfigured: 'Providers are configured via YAML file',
    exampleConfiguration: 'Example configuration',
    ready: 'Ready',
    useCommand: 'to run tests.',

    // Terminal
    testOutput: 'test-output.log',
    initiatingTest: 'Initiating test...',
    boundaryFound: 'Boundary found',

    // Theme
    language: 'Language',
    english: 'English',
    chinese: '中文',
  },
  zh: {
    // Sidebar
    dashboard: '控制台',
    runTest: '运行测试',
    history: '历史记录',
    config: '配置',
    systemReady: '系统就绪',

    // Home
    version: 'v0.1.0',
    productionReady: '生产就绪',
    heroTitle1: '测试你的模型',
    heroTitle2: '真实上下文窗口',
    heroDesc: '通过科学测试验证 API 提供商的宣传。测量实际上下文限制、检索准确性和吞吐量性能。',
    startTesting: '开始测试',
    viewReports: '查看报告',

    // Test Types
    boundaryTest: '边界测试',
    haystackTest: '大海捞针测试',
    tpsPerformance: 'TPS 性能',
    stabilityTest: '稳定性测试',
    binarySearch: '二分查找',
    positionRetrieval: '位置检索',
    throughputTest: '吞吐测试',
    consistencyCheck: '一致性检查',
    boundaryDesc: '通过二分查找找到最大上下文窗口大小。识别真实限制与宣传限制的差异。',
    haystackDesc: '在大量文本中找到关键信息。测试不同位置的检索能力。',
    tpsDesc: '测量不同输入大小的每秒 token 数。评估流式性能。',
    stabilityDesc: '运行重复测试验证一致性。检测不稳定响应。',
    runTestBtn: '运行测试',

    // Stats
    testsAvailable: '可用测试',
    providersSupported: '支持提供商',
    apiCompatible: 'API 兼容',
    accuracy: '准确度',
    positions: '位置',
    sizes: '大小',
    runs: '次',

    // Test Page
    providerConfig: '提供商配置',
    testSelection: '测试选择',
    boundaryParams: '边界测试参数',
    minChars: '最小字符',
    maxChars: '最大字符',
    tolerance: '容差',
    executeTests: '执行测试',
    runningTests: '测试运行中...',
    testFailed: '测试失败',
    testResults: '测试结果',
    copyJson: '复制 JSON',
    maxCharacters: '最大字符数',
    estTokens: '估算 Tokens',
    iterations: '迭代次数',
    passedTests: '通过测试',

    // Form Labels
    name: '名称',
    type: '类型',
    apiEndpoint: 'API 端点',
    model: '模型',
    apiKey: 'API 密钥',
    namePlaceholder: '例如: OpenAI GPT-4',
    endpointPlaceholder: 'https://api.openai.com/v1',
    modelPlaceholder: 'gpt-4-turbo',
    keyPlaceholder: 'sk-...',

    // Provider Types
    openaiCompatible: 'OpenAI 兼容',
    anthropicClaude: 'Anthropic Claude',
    ollamaLocal: 'Ollama (本地)',
    vllmServer: 'vLLM 服务',

    // Reports
    testHistory: '测试历史',
    viewAndAnalyze: '查看和分析过去的测试结果',
    refresh: '刷新',
    noTestHistory: '无测试历史',
    runFirstTest: '运行第一次测试以查看结果。',
    loading: '加载中...',
    date: '日期',
    actions: '操作',
    report: '报告',
    success: '成功',
    failed: '失败',

    // Providers Page
    providerConfiguration: '提供商配置',
    manageSettings: '管理你的 LLM 提供商设置',
    configurationFile: '配置文件',
    providersConfigured: '通过 YAML 文件配置提供商',
    exampleConfiguration: '配置示例',
    ready: '就绪',
    useCommand: '运行测试。',

    // Terminal
    testOutput: '测试输出.log',
    initiatingTest: '启动测试...',
    boundaryFound: '找到边界',

    // Theme
    language: '语言',
    english: 'English',
    chinese: '中文',
  },
} as const;

export type Language = 'en' | 'zh';
export type TranslationKey = keyof typeof translations.en;
