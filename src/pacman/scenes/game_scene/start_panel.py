# from src.core import PixelImage, Engine, ImageType
#
#
# class StartPanel:
#
#     def __init__(self, engine: Engine, parent: PixelImage, position: tuple[int | float]) -> None:
#         self.__engine: Engine = engine
#         self.__parent: PixelImage= parent
#
#         self.__start_wrapper: PixelImage = self.__new_start_wrapper()
#
#     def __new_start_wrapper(self) -> GRID_IMAGE:
#         window_width, windo_height = self.__engine.window_dimension
#         return self.__engine.new_image(
#             image_type=ImageType.GRID_IMAGE,
#             width=width,
#             height=height,
#             total_cols=1,
#             total_rows=1,
#             col=0,
#             row=0,
#             path="src/assests/menu/green_menu.png",
#             position=self.__position,
#         ).set_parent(self.__parent).to_center().create()
#
#

