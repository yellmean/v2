// 数据加载模块：仅负责数据请求和初始化加载
window.createDataLoader = function(states) {
  const { onMounted, watch } = Vue;
  const { ElMessage } = ElementPlus; // 从ElementPlus获取消息组件

  // 加载所有股票选项（下拉数据源）
  const loadAllStockOptions = async () => {
    try {
      const res = await window.Api.getAllStocks();
      states.allStockOptions.value = res.map(item => ({
        stockCode: item.stockCode || item.code,
        stockName: item.stockName || item.name
      }));
    } catch (err) {
      ElMessage.error('加载股票列表失败：' + (err.message || '网络异常'));
    }
  };

  // 获取股票分笔列表数据
  const fetchStockData = async () => {
    states.loading.value = true;
    try {
      const params = {
        page: states.currentPage.value,
        size: states.searchForm.pageSize,
        bs: states.searchForm.bs,
        stock: states.searchForm.stockCode ?? ""
      };
      const res = await window.Api.getStockList(params);
      states.stockData.value = res.data.map(item => ({
        ...item,
        tradeTime: window.Utils.formatTradeDateTime(item.tradeDate, item.tradeTime)
      }));
      states.totalCount.value = res.total || 0;
    } catch (err) {
      ElMessage.error('获取分笔数据失败：' + (err.message || '接口异常'));
    } finally {
      states.loading.value = false;
    }
  };

  // 获取对应日期股票分笔统计数据
  const fetchSummaryData = async () => {
    states.loading.value = true;
    try {
      // console.log(states.queryForm.tradeDate.toISOString());
      const params = {
        td: states.queryForm.tradeDate 
          ? new Date(new Date(states.queryForm.tradeDate).getTime() + 8 * 3600000).toISOString().slice(0, 10)
          : new Date(Date.now() + 8 * 3600000).toISOString().slice(0, 10)
      };
      // console.log(params)
      const res = await window.Api.getSummaryForDate(params);
      states.summaryForDateData.value = res.data.map(item => ({
        ...item,
	buyRealTimes: item.buyTimes - item.sellTimes
      }));
      states.totalCount.value = res.total || 0;
    } catch (err) {
      ElMessage.error('获取每日分笔统计数据失败：' + (err.message || '接口异常'));
    } finally {
      states.loading.value = false;
    }
  };

  // 获取公司数据
  const fetchCompany = async () => {
    try {
      const params = {
        stock: states.hoverStockCode.value ?? ""
      };
      console.log(params);
      const res = await window.Api.getCompany(params);
      states.companyData.value = res.data;
      console.log(states.companyData.value);

    } catch (err) {
      ElMessage.error('获取公司数据失败：' + (err.message || '接口异常'));
    }
  };

  // 获取股票大笔成交统计数据
  const fetchSummaryBigFscj = async () => {
    try {
      const params = {
        stock: states.hoverStockCode.value ?? ""
      };
      const res = await window.Api.getSummaryBigFscj(params);
      const reversedData = [...res.data].reverse();  // 先复制再反转，不影响原数组

      states.summaryData = res.data;
      states.categories = reversedData.map(z => z.tradeDate);
      states.buyTotalAmountData.value = reversedData.map(z => (z.buyTotalAmount || 0) / 10000);
      states.sellTotalAmountData.value = reversedData.map(z => (z.sellTotalAmount || 0) / 10000);
      states.buyRealAmountData.value = reversedData.map(z => (z.buyRealAmount || 0) / 10000);

    } catch (err) {
      ElMessage.error('获取统计数据失败：' + (err.message || '接口异常'));
    }
  };


  // 获取股票实时行情
  const fetchStockRealQuote = async () => {
    if (!states.hoverStock.value) {
      ElMessage.warning('请先选中表格中的股票');
      return;
    }

    try {
      const res = await window.Api.getStockRealQuote({
        invt: 2, fltt: 1, dect: 1,
        ut: 'fa5fd1943c7b386f172d6893dbfba10b',
        fields: 'f58,f734,f107,f57,f43,f59,f169,f301,f60,f170,f152,f177,f111,f46,f44,f45,f47,f260,f48,f261,f279,f277,f278,f288,f19,f17,f531,f15,f13,f11,f20,f18,f16,f14,f12,f39,f37,f35,f33,f31,f40,f38,f36,f34,f32,f211,f212,f213,f214,f215,f210,f209,f208,f207,f206,f161,f49,f171,f50,f86,f84,f85,f168,f108,f116,f167,f164,f162,f163,f92,f71,f117,f292,f51,f52,f191,f192,f262,f294,f295,f269,f270,f256,f257,f285,f286,f748,f747',
        secid: states.hoverStock.value
      });
      if (res.rc === 0 && res.data) {
        Object.assign(states.realtimeData, res.data);
        // ElMessage.success('实时行情更新成功');
      } else {
        ElMessage.error(`行情获取失败：${res.msg || '接口返回异常'}`);
      }
    } catch (err) {
      ElMessage.error('行情网络错误：' + (err.message || '请检查网络'));
    }
  };

  // 初始化加载
  onMounted(async () => {
    await loadAllStockOptions();
    await fetchStockData();
    await fetchSummaryData();
  });

  return { loadAllStockOptions, fetchStockData, fetchSummaryData, fetchCompany, fetchStockRealQuote, fetchSummaryBigFscj};
};
