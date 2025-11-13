// 计算属性模块：仅负责定义计算属性
window.createComputeds = function() {
  const { computed } = Vue;
  return {
    // 成交类型文本映射
    getBsText: computed(() => (bs) => {
      const map = { 0: '', 1: '卖', 2: '买', 4: '竞价' };
      return map[bs] || '';
    }),
    // 成交类型样式映射
    getBsStyle: computed(() => (bs) => ({
      color: bs === 2 ? 'red' : bs === 1 ? 'green' : 'gray',
      fontWeight: '500'
    }))
  };
};
