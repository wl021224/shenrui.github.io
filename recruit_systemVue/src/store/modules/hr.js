const state = {
  hrInfo: {
    hrId: null,
    companyId: null,
    checking: 0
  }
}

const mutations = {
  SET_HR_INFO(state, info) {
    state.hrInfo = info
  },
  UPDATE_CHECKING(state, checking) {
    state.hrInfo.checking = checking
  }
}

const actions = {
  // 更新HR信息
  updateHrInfo({ commit }, info) {
    commit('SET_HR_INFO', info)
  }
}

export default {
  namespaced: true,
  state,
  mutations,
  actions
} 