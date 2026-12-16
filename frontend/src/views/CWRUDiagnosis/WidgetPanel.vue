<template>
  <div class="widget-panel">
    <div class="widget-panel-header">
      <div class="widget-panel-title">{{ title }}</div>
    </div>
    <div class="widget-panel-main">
      <slot></slot>
    </div>
  </div>
</template>

<script setup lang="ts">
defineProps<{ title: string }>()
</script>

<style scoped lang="scss">
$beam: #99fffe;
$panel-bg: rgb(0 34 51 / 50%);

.widget-panel {
  position: relative;
  box-sizing: border-box;
  width: 100%;
  padding: 12px 16px;
  background:
    linear-gradient($beam, $beam) left -3px top 0,
    linear-gradient($beam, $beam) left -3px top -3px,
    linear-gradient($beam, $beam) right -3px top 0,
    linear-gradient($beam, $beam) right -3px top -3px,
    linear-gradient($beam, $beam) left -3px bottom 0,
    linear-gradient($beam, $beam) left -3px bottom -3px,
    linear-gradient($beam, $beam) right -3px bottom 0,
    linear-gradient($beam, $beam) right -3px bottom -3px;
  background-color: $panel-bg;
  background-repeat: no-repeat;
  background-size: 3px 16px, 16px 3px;
  border: 1px solid rgba(255,255,255,5%);

  .widget-panel-header {
    margin-bottom: 12px;
  }
  .widget-panel-title {
    font-size: 18px;
    font-weight: bold;
    color: #fff;
  }
}
</style>
