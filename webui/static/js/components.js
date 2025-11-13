// 全局组件注册模块：集中注册所有需要全局使用的组件
window.registerComponents = function(app) {
  // 1. 注册Element Plus图标组件
  if (window.ElementPlusIconsVue) {
    const icons = window.ElementPlusIconsVue;
    // 遍历所有图标并注册（同时支持PascalCase和kebab-case）
    for (const [componentName, component] of Object.entries(icons)) {
      // 注册PascalCase格式（如ArrowUp）
      app.component(componentName, component);
      // 注册kebab-case格式（如arrow-up），兼容模板中不同写法
      const kebabName = componentName.replace(/([A-Z])/g, '-$1').toLowerCase();
      app.component(kebabName, component);
    }
    console.log(`已注册${Object.keys(icons).length}个Element Plus图标组件`);
  }

  // 2. 可在此处添加自定义全局组件（示例）
  // app.component('StockSearch', {
  //   template: '<div>自定义搜索组件</div>'
  // });
};
