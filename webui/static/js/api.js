// 依赖Utils和axios（需在这两个之后加载）
window.Api = {
  // 获取大单明细列表
  getStockList(params) {
    return axios.get('/api/detail/bigfscj', { params })
      .then(res => res.data || { data: [], total: 0 })
      .catch(err => {
        console.error('获取大单明细失败：', err);
        return { data: [], total: 0 };
      });
  },


  // 获取对应日期大单汇总数据
  getSummaryForDate(params) {
    return axios.get('/api/summary/fordate', { params })
      .then(res => res.data || { data: [], total: 0 })
      .catch(err => {
        console.error('获取大单明细失败：', err);
        return { data: [], total: 0 };
      });
  },

  // 获取所有股票选项（下拉数据源）
  getAllStocks() {
    return axios.get('/api/stocks/bigfscj')
      .then(res => res.data || [])
      .catch(err => {
        console.error('获取股票选项失败：', err);
        return [];
      });
  },

  // 获取公司信息
  getCompany(params) {
    return axios.get('/api/company', { params })
      .then(res => res.data || {})
      .catch(err => {
        console.error('获取公司失败：', err);
        return [];
      });
  },

  // 获取指定股票大单成交统计数据
  getSummaryBigFscj(params) {
    return axios.get('/api/summary/bigfscj', { params })
      .then(res => res.data || { data: [], total: 0 })
      .catch(err => {
        console.error('获取股票数据失败：', err);
        return { data: [], total: 0 };
      });
  },

  // 获取股票实时行情（东方财富接口）
  getStockRealQuote(params) {
    // 添加防缓存时间戳
    const requestParams = { ...params, _: new Date().getTime() };
    // return axios.get('https://push2.eastmoney.com/api/qt/stock/get', { params: requestParams })
    // 使用代理到本地的行情接口
    return axios.get('/api/qt/stock/get', { params: requestParams })
      .then(res => res.data || { data: {}, rc: 1 })
      .catch(err => {
        console.error('获取股票最新行情失败：', err);
        return { data: {}, rc: 1 };
      });
  }
};
