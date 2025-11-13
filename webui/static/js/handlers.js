// 事件处理模块：仅负责交互逻辑，不包含数据请求
window.createHandlers = function(states, dataLoader) {
  const { Utils } = window; // 从全局获取工具函数
  const {nextTick, watch } = Vue;
  
  // 图表初始化
  const initChart = (dom, option) => {
    chartInstance = window.echarts.getInstanceByDom(dom) || window.echarts.init(dom);
    // 初始化时执行一次更新
    chartInstance.setOption(option);
    return chartInstance;
  };

  // 销毁图表
  const destoryChart = (chartInstance) => {
    if (chartInstance) {
      chartInstance.dispose();
    }
  };


  return {
    // 表格行hover：更新选中股票+触发行情加载
    handleRowHover: async (row) => {
      const stockKey = `${row.marketCode || ''}.${row.stockCode}`;
      if (!stockKey) return;

      states.hoverStock.value = stockKey;
      states.hoverStockCode.value = `${row.stockCode}`;
      dataLoader.fetchStockRealQuote(); // 调用数据加载器的方法
      dataLoader.fetchSummaryBigFscj();
      dataLoader.fetchCompany();

      watch(
	[
	  () => states.categories, 
	  () => states.buyTotalAmountData.value,
	  () => states.sellTotalAmountData.value,
	  () => states.buyRealAmountData.value
	], 
	() => {
	  // initChart(states.chartRef.value, states.option.value);
          // initChart(states.chart1Ref.value, states.option1.value);
	  const option = Utils.barChartOption(states.categories, states.buyRealAmountData.value);
          initChart(states.chartRef.value, option);
        }, 
	{ flush: 'post' }
      );

      // K线缓存逻辑
      if (states.klineCache[stockKey]) {
        states.klineUrls.minute = states.klineCache[stockKey].minute;
        states.klineUrls.day = states.klineCache[stockKey].day;
        states.klineUrls.week = states.klineCache[stockKey].week;
        return;
      }

      const klineUrls = {
        minute: `https://webquotepic.eastmoney.com/GetPic.aspx?imageType=rc&token=44c9d251add88e27b65ed86506f6e5da&nid=${stockKey}`,
        day: `https://webquoteklinepic.eastmoney.com/GetPic.aspx?nid=${stockKey}&type=&unitWidth=-3&ef=&formula=RSI&AT=1&imageType=KXL`,
        week: `https://webquoteklinepic.eastmoney.com/GetPic.aspx?nid=${stockKey}&type=&unitWidth=-1&ef=&formula=RSI&AT=1&imageType=KXL`
      };
      states.klineUrls.minute = klineUrls.minute;
      states.klineUrls.day = klineUrls.day;
      states.klineUrls.week = klineUrls.week;
      states.klineCache[stockKey] = klineUrls;
    },

    // 分页变更
    handlePageChange: (page) => {
      states.currentPage.value = page;
      dataLoader.fetchStockData();
    },

    // 分页变更(summary)
    handlePageChangeSummary: (page) => {
      states.currentPage.value = page;
      dataLoader.fetchSummaryData();
    },

    // 每页条数变更
    handlePageSizeChange: (size) => {
      states.searchForm.pageSize = size;
      states.currentPage.value = 1;
      dataLoader.fetchStockData();
    },

    // 每页条数变更（summary）
    handlePageSizeChangeSummary: (size) => {
      states.queryForm.pageSize = size;
      states.currentPage.value = 1;
      dataLoader.fetchSummaryData();
    },

    // 重置表单
    handleReset: () => {
      states.searchForm.stockCode = '';
      states.searchForm.bs = 0;
      states.searchForm.pageSize = 50;
      states.currentPage.value = 1;
      states.klineUrls.minute = states.klineUrls.day = states.klineUrls.week = '';
      states.realtimeData = {};
      dataLoader.fetchStockData();
    },

    // 重置表单（统计）
    handleResetSummary: () => {
      states.searchForm.pageSize = 50;
      states.currentPage.value = 1;
      states.klineUrls.minute = states.klineUrls.day = states.klineUrls.week = '';
      states.realtimeData = {};
      dataLoader.fetchSummaryData();
    },

    // 股票代码变更（防抖）
    handleStockCodeChange: Utils.debounce((val) => {
      states.searchForm.stockCode = val;
      states.currentPage.value = 1;
      dataLoader.fetchStockData();
    }),

    // 每页条数变更
    handlePageSizeChange: (size) => {
      states.searchForm.pageSize = size;
      states.currentPage.value = 1;
      dataLoader.fetchStockData();
    },

    handlePageSizeChangeSummary: (size) => {
      states.queryForm.pageSize = size;
      states.currentPage.value = 1;
      dataLoader.fetchSummaryData();
    },

    // 重置表单
    handleReset: () => {
      states.searchForm.stockCode = '';
      states.searchForm.bs = 0;
      states.searchForm.pageSize = 50;
      states.currentPage.value = 1;
      states.klineUrls.minute = states.klineUrls.day = states.klineUrls.week = '';
      states.realtimeData = {};
      dataLoader.fetchStockData();
    },

    // 重置表单（统计）
    handleResetSummary: () => {
      states.searchForm.pageSize = 50;
      states.currentPage.value = 1;
      states.klineUrls.minute = states.klineUrls.day = states.klineUrls.week = '';
      states.realtimeData = {};
      dataLoader.fetchSummaryData();
    },

    // 股票代码变更（防抖）
    handleStockCodeChange: Utils.debounce((val) => {
      states.searchForm.stockCode = val;
      states.currentPage.value = 1;
      dataLoader.fetchStockData();
    }),

  };
};
