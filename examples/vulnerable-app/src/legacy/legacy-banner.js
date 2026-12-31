// INTENTIONALLY VULNERABLE TEST FIXTURE - do not deploy. Values are fake.
// AngularJS 1.8.3 (end of life since 2021-12-31) banner still loaded through angular.json "scripts".
angular
  .module('legacyBanner', [])
  .config(['$sceProvider', function ($sceProvider) {
    $sceProvider.enabled(false);
  }])
  .controller('BannerCtrl', ['$scope', '$location', function ($scope, $location) {
    $scope.announcement = $location.search().note;
  }]);
// index.html: <div ng-app="legacyBanner" ng-controller="BannerCtrl"><p ng-bind-html="announcement"></p></div>
