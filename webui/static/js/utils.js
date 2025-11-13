// 暴露全局工具对象Utils
window.Utils = {
  // 格式化交易时间（YYYYMMDD + HHMMSS → YYYY-MM-DD HH:MM:SS）
  formatTradeDateTime(tradeDate, tradeTime) {
    if (!tradeDate || !tradeTime) return '';
    // 处理日期格式（如20231001 → 2023-10-01）
    // const dateStr = `${tradeDate.slice(0,4)}-${tradeDate.slice(4,6)}-${tradeDate.slice(6,8)}`;
    const dateStr = `${tradeDate}`;
    // 处理时间格式（如093000 → 09:30:00）
    const timeStr = `${tradeTime.slice(0,2)}:${tradeTime.slice(2,4)}:${tradeTime.slice(4,6)}`;
    return `${dateStr} ${timeStr}`;
  },

  // 格式化数字（保留2位小数，添加千分位）
  formatNumber(num) {
    if (isNaN(Number(num))) return '0.00';
    return Number(num).toLocaleString('zh-CN', {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2
    });
  },

  // 格式化成交额（万）（保留2位小数，添加千分位）
  formatAmount(num) {
    if (isNaN(Number(num))) return '0.00';
    return Number(num/10000).toLocaleString('zh-CN', {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2
    });
  },

  // 防抖函数（避免频繁触发）
  debounce(func, delay = 300) {
    let timer = null;
    return (...args) => {
      clearTimeout(timer);
      timer = setTimeout(() => func.apply(this, args), delay);
    };
  },

  // 实时行情数据格式化（针对东方财富接口）
  formatQuoteData(prop, value) {
    // 处理空值/异常值
    if ( prop == 'f58' ) { return value }
    if (value === undefined || value === null || value === '-' || value === '' || isNaN(Number(value))) {
      return '--';
    }
    value = Number(value);

    // 按字段类型格式化
    switch (prop) {
      // 价格类（除以100，保留2位小数）
      case 'f43': case 'f46': case 'f60': case 'f44': case 'f45': 
      case 'f71': case 'f51': case 'f52': case 'f31': case 'f33': 
      case 'f35': case 'f37': case 'f39': case 'f19': case 'f17': 
      case 'f15': case 'f13': case 'f11':
        return (value / 100).toFixed(2);

      // 百分比类（除以100，加%）
      case 'f170': case 'f171': case 'f168': case 'f191':
        return (value / 100).toFixed(2) + '%';

      // 涨跌额（除以100，保留2位小数）
      case 'f169':
        return (value / 100).toFixed(2);

      // 量能类（股→万手，保留2位小数）
      case 'f47': case 'f49': case 'f161': case 'f32': case 'f34': 
      case 'f36': case 'f38': case 'f40': case 'f20': case 'f18': 
      case 'f16': case 'f14': case 'f12':
        return (value / 10000).toFixed(2) + '万手';

      // 市值类（分→亿元，保留2位小数）
      case 'f116': case 'f117': case 'f48': case 'f84': case 'f85':
        return (value / 100000000).toFixed(2) + '亿';

      // 比率类（保留2位小数）
      case 'f50': case 'f162': case 'f164': case 'f167':
        return (value / 100).toFixed(2);

      // 纯文本/整数（直接显示）
      case 'f58': case 'f57': case 'f192':
        return value;

      case 'f107':
        return value === 1 ? "是" : "否";

      case 'f59':
        return value === 2 ? "是" : "否";

      // 其他字段默认处理
      default:
        return value.toString();
    }
  },
  
  //生成瀑布流柱状图数据
  barChartOption(category, data) {
    return {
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
        data: category,
        // 优化x轴标签显示
        axisLabel: {
          interval: 58, // 强制显示所有标签
          rotate: 0, // 标签旋转45度，避免重叠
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
          data: data,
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
  },

  waterfallChartOption(category, data) {
    const help = []; // 辅助堆叠的透明柱子数据（控制阶梯起点）
    const positive = []; // 正值数据（红色）
    const negative = []; // 负值数据（绿色，存储绝对值）
    let sum = 0; // 累计值，用于计算下一个柱子的起点

    // 1. 修正数据计算逻辑：确保后一个柱子起点 = 前一个柱子终点
    for (let i = 0; i < data.length; ++i) {
      const currentVal = data[i];
      // 拆分正负值：正值存positive，负值取绝对值存negative
      if (currentVal >= 0) {
        positive.push(currentVal);
        negative.push(0); // 用0占位，避免'-'导致图表异常
      } else {
        positive.push(0); // 用0占位
        negative.push(-currentVal);
      }

      // 计算辅助柱子数据（关键：控制阶梯起点）
      if (i === 0) {
        help.push(0); // 第一个柱子起点为0
      } else {
        sum += data[i - 1]; // 累计前一个值，得到当前柱子的起点
        help.push(sum);
      }
    }

    // 2. 修复ECharts废弃配置：移除normal层级、替换deprecated属性
    const option = {
      title: {
        text: '大单走势'
      },
      grid: {
        left: '3%',
        right: '4%',
        bottom: '3%',
        containLabel: true
      },
      xAxis: {
        type: 'category',
        splitLine: { show: false },
        data: category
      },
      yAxis: {
        type: 'value'
      },
      series: [
        // 辅助透明柱子：用于堆叠顶起主柱子，实现阶梯效果
        {
          type: 'bar',
          stack: 'all',
          // 修复：移除itemStyle.normal，直接配置样式
          itemStyle: {
            borderColor: 'rgba(0,0,0,0)', // 替换废弃的barBorderColor
            color: 'rgba(0,0,0,0)'
          },
          // 修复：emphasis样式移至emphasis.itemStyle
          emphasis: {
            itemStyle: {
              borderColor: 'rgba(0,0,0,0)',
              color: 'rgba(0,0,0,0)'
            }
          },
          data: help
        },
        // 正值柱子（红色）
        {
          name: 'positive',
          type: 'bar',
          stack: 'all',
          data: positive,
          itemStyle: {
            color: 'red'
          }
        },
        // 负值柱子（绿色）
        {
          name: 'negative',
          type: 'bar',
          stack: 'all',
          data: negative,
          itemStyle: {
            color: 'green'
          }
        }
      ]
    };
    return option;
  },

};
