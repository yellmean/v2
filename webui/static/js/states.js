// 状态管理模块：集中定义所有响应式状态
window.createStates = function() {
  const { reactive, ref, computed } = Vue;

  // 1. 提前单独定义所有响应式变量（确保computed能访问到）
  // 搜索表单状态
  const searchForm = reactive({
    stockCode: '',
    bs: 0,
    pageSize: 50
  });

  // 统计表单
  const queryForm = reactive({
    tradeDate: new Date(),
    pageSize: 1000
  });

  // 表格数据状态
  const stockData = ref([]);
  const summaryForDateData = ref([]);

  const allStockOptions = ref([]);
  const loading = ref(false);
  const totalCount = ref(0);
  const currentPage = ref(1);

  // 股票选中状态（用于行情/K线）
  const hoverStock = ref('');
  const hoverStockCode = ref('');

  // K线图状态
  const klineUrls = reactive({ minute: '', day: '', week: '' });
  const klineCache = reactive({});

  // 实时行情数据
  const realtimeData = reactive({});

  // 行情描述配置（标签+字段映射）—— 完整保留你原始的所有配置
  const descriptionsItems = ref([
    { label: '股票名称', prop: 'f58' },
    { label: '股票代码', prop: 'f57' },
    { label: '最新价', prop: 'f43' },
    { label: '今开', prop: 'f46' },
    { label: '昨收', prop: 'f60' },
    { label: '最高', prop: 'f44' },
    { label: '最低', prop: 'f45' },
    { label: '涨幅', prop: 'f170' },
    { label: '振幅', prop: 'f171' },
    { label: '涨跌', prop: 'f169' },
    { label: '均价', prop: 'f71' },
    { label: '涨停', prop: 'f51' },
    { label: '跌停', prop: 'f52' },
    { label: '成交量', prop: 'f47' },
    { label: '成交额', prop: 'f48' },
    { label: '换手率', prop: 'f168' },
    { label: '量比', prop: 'f50' },
    { label: '市盈(动)', prop: 'f162' },
    { label: '市盈TTM', prop: 'f164' },
    { label: '市净率', prop: 'f167' },
    { label: '总市值', prop: 'f116' },
    { label: '流通市值', prop: 'f117' },
    { label: '流通股本', prop: 'f84' },
    { label: '总股本', prop: 'f85' },
    { label: '委比', prop: 'f191' },
    { label: '委差', prop: 'f192' },
    { label: '外盘', prop: 'f49' },
    { label: '内盘', prop: 'f161' }
    /*
    { label: '是否注册制', prop: 'f107' },
    { label: '是否盈利', prop: 'f59' },
    { label: '卖五价', prop: 'f31' },
    { label: '卖五量', prop: 'f32' },
    { label: '卖四价', prop: 'f33' },
    { label: '卖四量', prop: 'f34' },
    { label: '卖三价', prop: 'f35' },
    { label: '卖三量', prop: 'f36' },
    { label: '卖二价', prop: 'f37' },
    { label: '卖二量', prop: 'f38' },
    { label: '卖一价', prop: 'f39' },
    { label: '卖一量', prop: 'f40' },
    { label: '买一价', prop: 'f19' },
    { label: '买一量', prop: 'f20' },
    { label: '买二价', prop: 'f17' },
    { label: '买二量', prop: 'f18' },
    { label: '买三价', prop: 'f15' },
    { label: '买三量', prop: 'f16' },
    { label: '买四价', prop: 'f13' },
    { label: '买四量', prop: 'f14' },
    { label: '买五价', prop: 'f11' },
    { label: '买五量', prop: 'f12' }
    */
  ]);

  //企业信息
  const companyData = ref({});

  // 大单统计数据
  const summaryData = reactive([]);

  // 柱状图相关变量
  const chartRef = ref(null);
  const chart1Ref = ref(null);
  // chartType: ref('bar'), // 保留你原始的注释
  const categories = reactive([]);
  const buyTotalAmountData = ref([]);
  const sellTotalAmountData = ref([]);
  const buyRealAmountData = ref([]);

  const option = computed(() => ({
    title: {
        text: '大单走势',
        left: 'center',
        textStyle: {
            fontSize: 16,
            fontWeight: 'bold'
        }
    },
    tooltip: {
        show: true,
        trigger: 'axis',
        axisPointer: {
            type: 'shadow' // 改为阴影指示器，更适合柱状图
        },
        // 自定义tooltip内容，显示x轴和y轴具体数据
        formatter: function(params) {
            const param = params[0];
            return `<div style="font-weight:bold;margin-bottom:5px;">${param.name}</div>
                    <div>净额: <span style="color:${param.color}">${param.value} 万</span></div>`;
        },
        backgroundColor: 'rgba(255, 255, 255, 0.9)',
        borderColor: '#ddd',
        borderWidth: 1,
        padding: 10,
        boxShadow: '0 2px 8px rgba(0, 0, 0, 0.1)',
        textStyle: {
            color: '#333'
        }
    },
    grid: {
        left: '3%',
        right: '4%',
        bottom: '15%', // 增加底部距离，避免x轴标签被截断
        containLabel: true
    },
    xAxis: {
        type: 'category',
        splitLine: { show: false },
        data: categories,
        // 优化x轴标签显示
        axisLabel: {
            interval: 0, // 强制显示所有标签
            rotate: 45, // 标签旋转45度，避免重叠
            align: 'right',
            verticalAlign: 'top',
            fontSize: 12
        },
        axisTick: {
            alignWithLabel: true // 刻度与标签对齐
        }
    },
    yAxis: {
        splitLine: {
            show: true,
            lineStyle: {
                color: '#f0f0f0'
            }
        },
        scale: true,
        type: 'value',
        name: '万',
        nameTextStyle: {
            padding: [0, 0, 0, 10] // 调整单位位置
        }
    },
    series: [
        {
            name: '净额',
            type: 'bar',
            stack: 'x',
            data: buyRealAmountData.value,
            itemStyle: {
                color: function(params) {
                    return params.value >= 0 ? 'red' : 'green';
                },
                borderRadius: [4, 4, 0, 0] // 顶部圆角，增强视觉效果
            },
            emphasis: {
                itemStyle: {
                    // 鼠标悬停时加深颜色
                    color: function(params) {
                        return params.value >= 0 ? '#cc0000' : '#008000';
                    }
                }
            },
            barWidth: '60%' // 调整柱子宽度
        }
    ]
}
  ));

  // 3. 返回所有原始变量（无任何删减）
  return {
    // 搜索表单状态
    searchForm,
    queryForm,
    // 表格数据状态
    stockData,
    summaryForDateData,
    allStockOptions,
    loading,
    totalCount,
    currentPage,
    // 股票选中状态
    hoverStock,
    hoverStockCode,
    // K线图状态
    klineUrls,
    klineCache,
    // 实时行情数据
    realtimeData,
    // 行情描述配置（完整保留）
    descriptionsItems,
    companyData,
    // 大单统计数据
    summaryData,
    // 柱状图相关
    chartRef,
    chart1Ref,
    categories,
    buyTotalAmountData,
    sellTotalAmountData,
    buyRealAmountData,
    // 图表配置
    option,
  };
};
